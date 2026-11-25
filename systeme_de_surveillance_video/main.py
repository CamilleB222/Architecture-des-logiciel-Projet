from acquisitionImage import AcquisitionImage
from PIL import Image

def main():
    a : AcquisitionImage = AcquisitionImage("http://192.168.1.64/","admin","linux111")

    tc = a.connection_camera()
    t = a.get_image()

    img_t = Image.fromarray(t)

    Image.fromarray()

    img_t.save("test.jpg", format="JPEG", quality=95)


    


if __name__ == "__main__":
    main()
