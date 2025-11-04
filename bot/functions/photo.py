from PIL import Image, ImageDraw, ImageFont

async def create_sticker_from_picture(res_rand):
    img = Image.open(res_rand)

    img.thumbnail(size=(512,512))
    img.save(res_rand)
     
    img.close()
    return res_rand