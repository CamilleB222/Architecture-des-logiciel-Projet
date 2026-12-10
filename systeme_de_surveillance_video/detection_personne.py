import time
from pathlib import Path
import numpy as np
import torch
from PIL import Image, ImageDraw #case rouge sur resulat
from functools import lru_cache #conserve le modele en memoire
from torchvision.models.detection import (
    fasterrcnn_resnet50_fpn_v2,
    FasterRCNN_ResNet50_FPN_V2_Weights
)

from torchvision.ops import nms
from detection_changement import DetectionDeChangement

#difference RGB minimale pour considerer un changement
SEUIL_RGB = 25 
#Nombre minimal de pixels modifies pour garder une section
SEUIL_PIXELS = 50
#Score de confiance minimal pour conserver une personne (80 %)
SEUIL_PERSONNE = 0.80

#Dimensions des sections
LARGEUR = 512
HAUTEUR = 400

#les sections se chevauchent pour pas manquer des changements
PAS_X = 400
PAS_Y = 300

#Nombre max de section
TAILLE_LOT = 8

#On recoit la matrice avec les pixels modifies
#On divise la matrice en sections de 512x400 pixels
#On compte le nombre de pixels modifies dans chaque section
#On garde que les sections avec au moins 50 pixels modifies
#On retourne liste des coordonnées (x, y) des sections retenues
#nombre total de sections possibles
def choisir_sections(masque, device):

    #torch.as_tensor() convertit la matrice en tenseur (Matrice3D pour les images).
    #device=device place le tenseur sur le GPU si CUDA est disponible.
    # 1 signifie effectuer une rotation de 90 degrés.
    #(0, 1) représente les deux axes de la matrice
    #on fait la rotation pour permettre la detection
    masque = torch.rot90(
        torch.as_tensor(masque, device=device), 1, (0, 1)
    )

    #.shape retourne les dimensions de la matrice3D
    #h reçoit la hauteur et w reçoit la largeur
    h, w = masque.shape

    #range(début, fin, pas) génère une suite de positions.
    #list() transforme cette suite en liste Python.
    xs = list(range(0, w - LARGEUR + 1, PAS_X))
    ys = list(range(0, h - HAUTEUR + 1, PAS_Y))

    #verifie si la derniere section atteint la bordure droite.
    #sinon on ajoute une dernière position.
    if w - LARGEUR not in xs:
        xs.append(w - LARGEUR)

    #bordure inférieure
    if h - HAUTEUR not in ys:
        ys.append(h - HAUTEUR)

    #Transformer la matrice en image intégrale pour compter les pixels modifiés par section.
    #True  = pixel modifié
    #False = pixel inchangé
    #.cumsum(0) calcule les sommes verticalement.
    #.cumsum(1) calcule ensuite les sommes horizontalement.
    #chaque position contient la somme des pixels modifiés depuis le coin supérieur gauche.
    #torch.nn.functional.pad() ajoute une bordure de zéros.
    integral = torch.nn.functional.pad(
        (masque != 0).int().cumsum(0).cumsum(1),
        (1, 0, 1, 0)
    )

    x = torch.tensor(xs, device=device)
    y = torch.tensor(ys, device=device)

    
    #somme = bas_droite - haut_droite - bas_gauche + haut_gauche
    compte = (
        integral[y + HAUTEUR][:, x + LARGEUR]
        - integral[y][:, x + LARGEUR]
        - integral[y + HAUTEUR][:, x]
        + integral[y][:, x]
    )

    #garder seulement les sections avec au moins 50 pixels modifiés
    #.nonzero() retourne les positions qui respectent la condition
    #.tolist() convertit les résultats en liste Python
    sections = [
        (xs[j], ys[i])
        for i, j in (compte >= SEUIL_PIXELS).nonzero().tolist()
    ]

    #Retourner les coordonnées des sections et leur nombre total
    return sections, len(xs) * len(ys)


#recoit les images et la matrice de changement et le modele PyTorch
#elle selectionne les sections modifiees et recherche les personnes
#elle retourne les rectangles et les scores et le nombre de sections
def detecter_personnes(images, masque, modele, device):

    #Récuperer les sections selectionnes et le nombre total
    sections, total = choisir_sections(masque, device)

    #Convertir les images NumPy en tenseurs PyTorch
    #.to(device) envoie les données sur GPU
    #.permute() réorganise les dimensions pour PyTorch (RGB, hauteur, largeur)
    #torch.rot90() tourne les images de 90 degrés
    #.contiguous() organise les données de façon continue en mémoire
    tenseurs = [
        torch.rot90(
            torch.from_numpy(img).to(device).permute(2, 0, 1),
            1, (1, 2)
        ).contiguous()
        for img in images
    ]

    #preparer toutes les sections des deux images
    #k représente le numero de l'image et xy la position de la section
    taches = [
        (k, x, y)
        for k in range(len(images))
        for x, y in sections
    ]

    #Creer une liste pour conserver les rectangles et les scores
    #Une liste est créée pour chacune des images
    boites = [[] for _ in images]
    scores = [[] for _ in images]

    #Analyse les sections par groupe de 8
    for i in range(0, len(taches), TAILLE_LOT):

        #Recupere le prochain groupe de sections
        lot = taches[i:i + TAILLE_LOT]

        #Decoupe les sections directement sur GPU (gagner 1s)
        #.float() convertit en nombres décimaux
        #.div_(255.0) normalise les couleur entre 0 et 1
        entrees = [
            tenseurs[k][:, y:y + HAUTEUR, x:x + LARGEUR]
            .float().div_(255.0)
            for k, x, y in lot
        ]

        #desactive le calcul des gradients pendant la reconnaissance
        #autocast() utilise la précision mixte FP16 sur GPU
        #permet de réduire certains calculs
        with torch.inference_mode(), torch.autocast(
            device_type="cuda",
            dtype=torch.float16,
            enabled=(device.type == "cuda")
        ):

            #envoyer les sections au modèle Faster R-CNN
            #le modèle retourne les rectangles et les classes et les scores
            resultats = modele(entrees)

        #parcoure les résultats pour chaque section analyser
        for (k, x, y), resultat in zip(lot, resultats):

            #garde seulement la classe 1 qui correspond aux personnes
            #le seuil de confiance de 0.80 est déjà appliqué par le modèle
            valides = resultat["labels"] == 1

            #replace les rectangles dans l'image complète
            decalage = torch.tensor(
                [x, y, x, y], device=device, dtype=torch.float32
            )

            #ajoute les rectangles des personnes detecters
            boites[k].append(
                resultat["boxes"][valides].float() + decalage
            )

            #conserve les score de confiance associés
            scores[k].append(resultat["scores"][valides].float())

    #prepare les résultats
    sorties = []

    #parcoure les rectangles et les scores de chaque image
    for b, s in zip(boites, scores):

        #si aucune section est analyser on retourne des tableaux vides
        if not b:
            sorties.append((np.empty((0, 4)), np.empty(0)))
            continue

        #torch.cat() regroupe tous les résultats dans une meme matrice3D
        b = torch.cat(b)
        s = torch.cat(s)

        #nms() elimine les rectangles en double
        #0.35 est le seuil de chevauchement entre les rectangles (pour pas manquer de personne)
        indices = nms(b, s, 0.35)

        #conserve les rectangles sélectionnés
        #.cpu() transfere les resultats vers le processeur
        #.numpy() reconvertit les matrices3D en matrices numpy
        sorties.append((
            b[indices].cpu().numpy(),
            s[indices].cpu().numpy()
        ))

    #retourne les resultats des images et le nombre de sections
    return sorties, len(sections), total


#initialise la reconnaissance des personnes
#le modele est charger une seule fois et conserver en mémoire
@lru_cache(maxsize=1)
def initialiser_detection():

    #utilise le GPU s'il est disponible
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    torch.backends.cudnn.benchmark = False

    #charge Faster R-CNN avec nos paramètres optimisés
    modele = fasterrcnn_resnet50_fpn_v2(
        weights=FasterRCNN_ResNet50_FPN_V2_Weights.DEFAULT,
        min_size=400,
        max_size=600,
        box_score_thresh=SEUIL_PERSONNE,
        rpn_pre_nms_top_n_test=300,
        rpn_post_nms_top_n_test=100,
        box_detections_per_img=20
    ).to(device).eval()

    #initialise la comparaison RGB avec CuPy
    detection = DetectionDeChangement(SEUIL_RGB)

    return detection, modele, device


#fonction que le controleur utilisera pour analyser deux images
#elle compare les images et sélectionne les sections et détecte les personnes

def analyser_images(image1, image2, sensibilite : str):
    #modifier le seuil personne
    global SEUIL_PERSONNE
    if sensibilite == "Faible":
        SEUIL_PERSONNE = 0.99
    else:
        SEUIL_PERSONNE = 0.80


    #recupere le modele CuPy et le GPU deja initialises
    detection, modele, device = initialiser_detection()

    #compare les deux images RGB avec CuPy
    masque, pourcentage = detection.comparer_images(image1, image2)

    #reconnait les personnes dans les sections modifiees
    resultats, nb_sections, nb_total = detecter_personnes(
        [image1, image2], masque, modele, device
    )

    #cree limage pour l'alerte seulement si une personne est detectee
    #recupere les rectangles et scores de la deuxieme image
    boites, scores = resultats[1]

    #aucune image d'alerte par defaut
    image_alerte = None

    #creer l'image seulement si une personne est detectee
    if len(boites) > 0:

        #tourne l'image dans le meme sens que la detection
        image_alerte = Image.fromarray(
            np.ascontiguousarray(np.rot90(image2))
        )

        #prepare le dessin
        dessin = ImageDraw.Draw(image_alerte)

        #dessiner les rectangles rouges et les scores
        for boite, score in zip(boites, scores):
            dessin.rectangle(boite.tolist(), outline="red", width=5)
            dessin.text(
                (boite[0], max(0, boite[1] - 15)),
                f"{score:.2f}",
                fill="red"
            )


    #resultat pour controleur
    personnes = []

    for boites, scores in resultats:

        detections = []

        for boite, score in zip(boites, scores):
            detections.append({
                "rectangle": boite.tolist(),
                "confiance": float(score)
            })

        personnes.append(detections)

    #retourner les informations utiles au controleur
    return {
        "pourcentage_changement": pourcentage,
        "sections_analysees": nb_sections,
        "sections_totales": nb_total,
        "personnes": personnes,
        "image_alerte": image_alerte
    }
