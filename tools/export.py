"""Write assets/colors.bin: P(class | sRGB), uint8, class-major [15][r][g][b] on a 32^3 grid. Order of classes as in survey.CLASSES."""
from model import *
P = build()
q = np.round(P * 255).astype(np.uint8)
q.tofile(os.path.join(ROOT, 'assets', 'colors.bin')); print(q.shape, q.nbytes)
