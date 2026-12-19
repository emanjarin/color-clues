"""Parse the xkcd colour survey dump (published by its author for others to analyze) into data/raw/survey.npz, mapping free-text names to classes.
Get it first: curl -o data/raw/colorsurvey.tar.gz https://xkcd.com/color/colorsurvey.tar.gz  (and untar mainsurvey_sqldump.txt)"""
import re, os, collections, numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
RAW = os.path.join(ROOT, 'data', 'raw')
# 12 selectable classes, then background classes that only compete for space
CLASSES = ['red','orange','yellow','lime','green','olive','teal','blue','violet','pink','brown','gray','white','black','beige']
EXACT = {}
def put(c, names):
    for n in names.split(','): EXACT[n.strip()] = c
put('red','red,maroon,burgundy,crimson,scarlet,brick,brick red,wine,blood,blood red,cherry,cherry red,dark red,bright red,light red,deep red,wine red,cranberry,tomato,tomato red,rust red,dull red')
put('orange','orange,tangerine,pumpkin,dark orange,light orange,bright orange,burnt orange,red orange,reddish orange,orange red,apricot,coral,yellow orange,amber')
put('yellow','yellow,gold,mustard,mustard yellow,lemon,bright yellow,dark yellow,light yellow,pale yellow,golden yellow,goldenrod,golden,pastel yellow,canary')
put('lime','lime,lime green,chartreuse,yellow green,yellowish green,greenish yellow,green yellow,bright lime,light lime,neon yellow,lime yellow,light yellow green,bright lime green,electric lime,pea green,apple green')
put('green','green,dark green,light green,bright green,forest green,forest,kelly green,grass green,grass,hunter green,pale green,mint,mint green,sage,sage green,emerald,emerald green,neon green,pastel green,moss,moss green,pine,pine green,medium green,dull green,grey green,gray green,greyish green,grayish green,jade,leaf green,spring green,deep green,british racing green,muted green,dusty green,bottle green,blue green,bluish green,seafoam green,sea green,sea foam green,teal green')  # names ending in green are greens
put('olive','olive,olive green,dark olive,dark olive green,olive drab,army green,light olive,khaki green,drab green,light olive green,avocado,avocado green,swamp green,drab,olive brown,brownish green,brown green,camo green,military green,puke green,baby poop green')
put('teal','teal,turquoise,cyan,aqua,aquamarine,green blue,greenish blue,dark teal,light teal,seafoam,dark turquoise,light turquoise,bright teal,teal blue,dark cyan,dark aqua,light aqua,blue/green,seafoam blue,bright turquoise,light cyan')
put('blue','blue,dark blue,light blue,sky blue,navy,navy blue,royal blue,bright blue,baby blue,pale blue,cornflower blue,cornflower,cobalt,cobalt blue,azure,cerulean,slate blue,steel blue,medium blue,powder blue,deep blue,grey blue,gray blue,electric blue,midnight blue,dark navy,sky,denim,greyish blue,grayish blue,denim blue,dark sky blue,pastel blue,dusty blue,midnight,true blue')
put('violet','violet,purple,lavender,lilac,indigo,dark purple,light purple,bright purple,plum,periwinkle,royal purple,mauve,pale purple,eggplant,deep purple,blue violet,blue purple,bluish purple,dark violet,light violet,purple blue,pastel purple,amethyst,grape,medium purple,dark lavender,light lavender,aubergine,dusty purple,purplish blue,violet blue,dark indigo,blurple,dull purple,grey purple')
put('pink','pink,hot pink,magenta,fuchsia,fuschia,light pink,dark pink,bright pink,salmon,rose,pale pink,salmon pink,dusty rose,peach,bubblegum,bubblegum pink,baby pink,neon pink,deep pink,dusty pink,dark magenta,dark rose,bright magenta,purple pink,pink purple,purplish pink,raspberry,pastel pink,light magenta,watermelon,coral pink,rose pink,dull pink,light salmon,dark salmon,muted pink,medium pink,hot magenta,dark fuchsia')
put('brown','brown,dark brown,light brown,chocolate,chocolate brown,rust,tan brown,sienna,burnt sienna,reddish brown,red brown,copper,umber,bronze,medium brown,mahogany,ochre,mud,mud brown,coffee,milk chocolate,yellowish brown,yellow brown,poop,poop brown,shit,shit brown,greenish brown,terracotta,terra cotta,caramel,dirt brown,dirt,mocha,clay,brick brown,raw sienna,raw umber,burnt umber,orange brown,golden brown,dull brown')
put('gray','gray,grey,dark grey,dark gray,light grey,light gray,slate,slate grey,slate gray,charcoal,charcoal grey,charcoal gray,silver,medium grey,medium gray,steel grey,steel gray,steel,gunmetal,warm grey,cool grey,green grey,greenish grey,greenish gray,blue grey,blue gray,bluish grey,bluish gray,brownish grey,purple grey,purplish grey,pinkish grey,pale grey,taupe,ash,smoke')
put('white','white,off white,ivory')
put('black','black')
put('beige','beige,tan,cream,sand,khaki,light tan,dark tan,flesh,skin,buff,dark beige,light beige,sandstone,fawn,camel')
if __name__ == '__main__':
    ans = re.compile(r'INSERT INTO "answers" VALUES\(\d+,(\d+),[\d.]+,(\d+),(\d+),(\d+),\'(.*)\'\);')
    usr = re.compile(r"INSERT INTO \"users\" VALUES\((\d+),")
    cb = {}; miss = collections.Counter(); out = []; tot = 0
    for line in open(os.path.join(RAW, 'mainsurvey_sqldump.txt'), encoding='utf-8', errors='replace'):
        if line.startswith('INSERT INTO "users"'):
            m = usr.match(line)
            if not m: continue
            f = line.rstrip().rstrip(');').rsplit(',', 4)      # …,colorblind,ychrom,'sample',spamprob
            h = re.match(r"INSERT INTO \"users\" VALUES\((\d+),'[^']*',[^,]*,'[^']*',(?:NULL|'(?:[^']|'')*'),(?:NULL|'(?:[^']|'')*'),([^,]*),([^,]*),([^,]*),", line)
            if h:
                try: sp = float(f[-1])
                except ValueError: sp = 1.0
                cb[int(h[1])] = (h[4], sp)
        else:
            m = ans.match(line)
            if not m: continue
            tot += 1
            n = re.sub(r'\s+', ' ', m[5].lower().replace('-', ' ')).strip()
            c = EXACT.get(n)
            if c is None: miss[n] += 1; continue
            u = cb.get(int(m[1]))
            if u is None or u[1] > .1 or u[0] not in ('0', '1'): continue
            out.append((int(m[2]), int(m[3]), int(m[4]), CLASSES.index(c), int(u[0])))
    a = np.array(out, dtype=np.uint8)
    np.savez_compressed(os.path.join(RAW, 'survey.npz'), a=a)
    print('answers', tot, 'kept', len(a), 'colour-blind', int(a[:, 4].sum()))
    print('top unmapped', miss.most_common(60))
    for i, c in enumerate(CLASSES): print(c, int(((a[:, 3] == i) & (a[:, 4] == 0)).sum()), int(((a[:, 3] == i) & (a[:, 4] == 1)).sum()))
