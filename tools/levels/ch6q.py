# Chapter 6 · The Acute Abdomen: levels of the questions (their wording was already in full sentences).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lvrew import make
QLV = {
'acute-abdomen': '312122233222322',
'appendicitis': '213222333332223',
'obstruction': '111213232332223',
'volvulus': '133323332322232',
'peritonitis': '232312332332222',
}
CARDS, QS = make({}, {}, QLV)
