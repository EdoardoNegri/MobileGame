from PIL import Image
a=[Image.open(f'v{i}.png').resize((590,1278)) for i in range(1,7)];o=Image.new('RGB',(1770,2556));[o.paste(k,((i%3)*590,(i//3)*1278)) for i,k in enumerate(a)];o.save('v.png')
