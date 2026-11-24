import os
import sys
import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError
from dotenv import load_dotenv

# --- Paramètres à adapter ---
ENDPOINT_URL = "https://s3.servadanac.ca"
BUCKET_NOM = "surveillance"
REGION_NAME = "garage"
PREFIXE_DOSSIER = ""
JOURS_RETENTION = 1


def main() -> None:
  load_dotenv()
  access_key = os.getenv("GARAGE_KEY_ID")
  secret_key = os.getenv("GARAGE_SECRET_KEY")

  if not access_key or not secret_key:
    print(
        "Erreur : Les variables d'environnement GARAGE_KEY_ID et"
        " GARAGE_SECRET_KEY doivent être définies.",
        file=sys.stderr,
    )
    sys.exit(1)

  s3 = boto3.client(
      "s3",
      endpoint_url=ENDPOINT_URL,
      aws_access_key_id=access_key,
      aws_secret_access_key=secret_key,
      region_name=REGION_NAME,
      config=Config(
          signature_version="s3v4",
          s3={"addressing_style": "path"},
      ),
  )

  try:
    s3.put_bucket_lifecycle_configuration(
        Bucket=BUCKET_NOM,
        LifecycleConfiguration={
            "Rules": [
                {
                    "ID": f"expiration-{JOURS_RETENTION}-jour",
                    "Status": "Enabled",
                    "Filter": {"Prefix": PREFIXE_DOSSIER},
                    "Expiration": {"Days": JOURS_RETENTION},
                }
            ]
        },
    )
    print(
        f"Règle d'expiration ({JOURS_RETENTION} jour) appliquée sur"
        f" '{BUCKET_NOM}'."
    )

    # Vérification immédiate
    config_active = s3.get_bucket_lifecycle_configuration(Bucket=BUCKET_NOM)
    print("Configuration enregistrée :", config_active["Rules"])

  except ClientError as e:
    code = e.response.get("Error", {}).get("Code", "Inconnu")
    print(f"Erreur S3 ({code}) : {e}", file=sys.stderr)
    if code == "AccessDenied":
      print(
          "-> Vérifie que la clé possède bien la permission 'Owner' sur ce"
          " bucket.",
          file=sys.stderr,
      )
    sys.exit(1)
  except BotoCoreError as e:
    print(f"Erreur de connexion S3 : {e}", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
  main()