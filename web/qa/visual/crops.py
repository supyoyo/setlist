from PIL import Image,ImageDraw,ImageOps
C=[('a2_4',(0,2356,300,2556),3,'ranked home bottom'),('t1_0',(0,900,300,1100),3,'wall 7 left edge'),('t1_5',(100,2380,700,2556),1.5,'ranked 4 bottom'),('a1_5',(60,700,560,1100),1.8,'scatter'),('t2_1',(60,1000,1160,1700),.82,'poster text'),('a2_1',(60,680,660,1250),1.5,'record'),('a2_0',(60,700,1160,1250),.82,'shelf'),('a2_3',(180,1500,900,1950),1.25,'solo text'),('t2_4',(480,0,720,520),1.7,'poster home'),('a1_7',(80,1400,700,2000),1.45,'spiral black'),('e1_1',(0,1800,300,2001),3,'SE wall'),('t2_7',(60,1000,1160,1500),.82,'shelf paper')]
o=Image.new('RGB',(4*910,3*920),'#c33')
for i,(f,b,z,t) in enumerate(C):
    im=Image.open(f'out/full_{f}.png').crop(b); im=im.resize((round(im.width*z),round(im.height*z)),0 if z>=2 else 1); im=im.crop((0,0,min(900,im.width),min(880,im.height))); x,y=i%4*910+5,i//4*920+5; o.paste(im,(x,y)); ImageDraw.Draw(o).text((x+4,y+885),t,fill='white',font_size=26)
o.save('out/crops.png')
# banding: ground only, contrast stretched
o=Image.new('RGB',(5*400,870))
for i,f in enumerate(('a1_1','a1_4','a1_2','a2_3','a1_7')):
    im=Image.open(f'out/full_{f}.png').crop((0,0,1179,700)); im=ImageOps.autocontrast(im.resize((590,350),1)); o.paste(im.resize((395,234)),(i*400,0)); c=Image.open(f'out/full_{f}.png').crop((0,300,300,600)); o.paste(ImageOps.autocontrast(c).resize((395,395),0),(i*400,250))
o.save('out/band.png')
