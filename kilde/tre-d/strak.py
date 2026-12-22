"""Hvilke øvelser som skal ha strake armer / full dybde. Brukes av bake.strekk."""
import re
NEI=r"(sissy squat|leg extension|hip a[bd]d|russian twist|spider crawl|side plank|plank|leg curl|windmill|bent press|battling|halo|figure 8|side bend|side jackknife|elbow to knee|renegade|wall|turkish|muscle up|burpee|wiper|cuban|arnold|kipping|bear crawl|sandbag|atlas|keg|finger|wrist|pronation|supination|leg-over|extended range|walking|lunge|step-up|split squat|ab wheel|rollout|fallout|leg press|heel touch|upright|high pull|clean|snatch|jerk|circus|swing|kettlebell pass|judo|spell|pallof|slam|sit-up|crunch|good morning|bent arm)"
ALLE=r"(around the worlds|\bfly|flye|crossover|cross over|iron cross|straight-arm|straight arm|lateral raise|side lateral|front raise|deltoid raise|single dumbbell raise|y-raise|scaption|crucifix|shoulder raise|incline raise|lat pullover|pull apart|decline barbell pullover|dumbbell pullover|front cable raise|incline dumbbell raise|straight raise|front delt raise|raise over head|raise above head|power partials|rear delt|rear-delt|pec deck)"
IKKE_ALLE=r"(machine lateral|row|upright|bodyweight fly)"
DYP=r"(bench press|chest press|floor press|incline press|decline press|dumbbell press$|neck press|smith press|chain press|machine press|board press|pin press|close-grip ez-bar press|incline dumbbell bench|jm press)"
IKKE_DYP=r"(overhead|shoulder|seated|standing|board|pin press|floor|cable chest|powerlifting\))"
KROPP=r"(pull-up|chin-up|\bchin\b|chins|dips\b|inverted row|body row|bodyweight mid row|suspended row|push-up|body tricep press|scapular pull)"
IKKE_KROPP=r"(side plank|clock|plyo|single-arm|one-arm|one arm|bench dips|machine|bosu|pulldown|depth|wiper|biased)"
def strak(n):
    q=n.lower()
    if re.search(KROPP,q) and not re.search(IKKE_KROPP,q): return 'kropp'
    if re.search(ALLE,q) and not re.search(IKKE_ALLE,q): return 'alle'
    if re.search(NEI,q): return 'nei'
    return None
def dyp(n): q=n.lower();return bool(re.search(DYP,q)) and not re.search(IKKE_DYP,q)
