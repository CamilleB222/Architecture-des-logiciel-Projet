from acquisitionImage import AcquisitionImage
from PIL import Image

def main():
    a : AcquisitionImage = AcquisitionImage("","","")

    t = a.get_image()

    img_t = Image.fromarray(t)

    img_t.save("test.jpg", format="JPEG", quality=95)


    


if __name__ == "__main__":
    main()
