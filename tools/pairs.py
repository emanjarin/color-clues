"""Check the wizard's colour pairs: easy for normal vision, hard for simulated deutan/protan (Machado et al. 2009)."""
import numpy as np
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
enc = lambda x: np.where(x <= .0031308, 12.92 * x, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
M1 = np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
M2 = np.array([[.2104542553,.7936177850,-.0040720468],[1.9779984951,-2.4285922050,.4505937099],[.0259040371,.7827717662,-.8086757660]])
lab = lambda l: np.cbrt(np.clip(l, 0, None) @ M1.T) @ M2.T
rgb = lambda L: ((L @ np.linalg.inv(M2).T) ** 3) @ np.linalg.inv(M1).T
CVD = {'deutan 1.0':[[.367322,.860646,-.227968],[.280085,.672501,.047413],[-.011820,.042940,.968881]],'deutan 0.6':[[.498864,.674741,-.173604],[.205199,.754872,.039929],[-.011131,.030969,.980162]],
       'protan 1.0':[[.152286,1.052583,-.204868],[.114503,.786281,.099216],[-.003882,-.048116,1.051998]],'protan 0.6':[[.385450,.769005,-.154455],[.100526,.829802,.069673],[-.007442,-.022190,1.029632]]}
for k, m in CVD.items(): assert np.allclose(np.sum(m, 1), 1, atol=2e-5), k
lch = lambda L, C, h: np.array([L, C * np.cos(np.radians(h)), C * np.sin(np.radians(h))])
# name: (A, B) as OKLCH, same lightness
PAIRS = {'red-green':((.58,.13,33),(.58,.13,125)),'green-brown':((.50,.085,128),(.50,.085,58)),'lime-yellow':((.86,.17,121),(.86,.17,95)),
 'violet-blue':((.52,.14,300),(.52,.14,268)),'pink-gray':((.70,.085,350),(.70,.0,0)),'teal-gray':((.62,.07,178),(.62,.0,0)),'control':((.68,.11,250),(.68,.11,85))}
if __name__ == '__main__':
    print('chroma distance x100 at level 1 / .6 / .35')
    for n, (a, b) in PAIRS.items():
        A, B = lch(*a), lch(*b); row = []
        for g in (A, B): assert (rgb(g) > -.005).all() and (rgb(g) < 1.005).all(), (n, rgb(g))
        f = lambda m: ' '.join('%4.1f' % (100 * np.linalg.norm((lab(rgb(A) @ m.T) - lab(rgb(A + (B - A) * t) @ m.T))[1:])) for t in (1, .6, .35))
        print('%-12s normal %s' % (n, f(np.eye(3))), *(' | %s %s' % (k, f(np.array(m))) for k, m in CVD.items()))
