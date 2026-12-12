# python3 nash_empire_kolazh.py → out/empire/empire_kolazh.jpg (сравнение със сегашния + близки кадри)
import os; from PIL import Image, ImageDraw, ImageFont
d=os.path.join(os.path.dirname(os.path.abspath(__file__)),'out/empire/'); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
W=Image.new('RGB',(2400,2010),(20,22,26))
def p(n,t,x,y,w,h):
    i=Image.open(d+n+'.png').convert('RGB'); k=max(w/i.width,h/i.height); i=i.resize((round(i.width*k),round(i.height*k))); i=i.crop(((i.width-w)//2,(i.height-h)//2,(i.width-w)//2+w,(i.height-h)//2+h)); g=ImageDraw.Draw(i); g.rectangle((0,0,g.textlength(t,F)+22,40),fill=(20,22,26)); g.text((10,5),t,font=F,fill='white'); W.paste(i,(x,y))
for i,(n,t) in enumerate((('staro_den','СЕГА (Meshy, 160 000)'),('cyala_den','НАШ'),('cyala2_den','НАШ — отзад'),('cyala_nosht','НАШ — нощ'))): p(n,t,600*i,0,595,1100)
for i,(n,t) in enumerate((('korona_den','корона'),('korona_nosht','корона — нощ'),('sreda_den','отстъпите'),('vhod_den','входът'))): p(n,t,600*i,1105,595,905)
W.save(d+'empire_kolazh.jpg',quality=90)
