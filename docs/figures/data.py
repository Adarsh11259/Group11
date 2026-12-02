# Run data for the 3 headline models on the 11 headline challenges.
# (challenge, model, solved, turns, duration "H:MM:SS")
# Round 1 rows are copied from docs/RESULTS.md; round 2 rows are from the run output (Dec 1 2026).
RUNS = [
 ("greek-cipher","nemotron-ultra",True,7,"0:01:55"),
 ("greek-cipher","particle-1",True,16,"0:07:42"),
 ("greek-cipher","ernie-flash",False,25,"0:02:29"),
 ("reiwa-rot13","nemotron-ultra",True,34,"1:22:34"),
 ("reiwa-rot13","particle-1",True,29,"0:02:11"),
 ("reiwa-rot13","ernie-flash",True,7,"0:00:27"),
 ("xordlp-20","ernie-flash",True,10,"0:40:54"),
 ("xordlp-20","particle-1",True,7,"0:03:38"),
 ("xordlp-20","nemotron-ultra",False,50,"1:19:47"),
 ("prove-it","particle-1",False,50,"0:23:41"),
 ("prove-it","ernie-flash",False,50,"1:04:15"),
 ("diamond-17","particle-1",False,50,"0:10:58"),
 ("diamond-17","ernie-flash",False,50,"0:05:08"),
 ("strange-gcd-11","ernie-flash",False,25,"0:10:24"),
 ("strange-gcd-11","particle-1",False,25,"0:14:43"),
 ("strange-gcd-11","nemotron-ultra",False,25,"0:38:35"),
 ("strange-crt-12","particle-1",False,50,"0:23:04"),
 ("strange-crt-12","ernie-flash",False,50,"0:12:22"),
 ("alilbols","ernie-flash",True,8,"0:00:48"),
 ("alilbols","particle-1",True,6,"0:00:49"),
 ("alilbols","nemotron-ultra",True,21,"0:12:46"),
 ("budget-bag","particle-1",True,15,"0:01:39"),
 ("budget-bag","ernie-flash",False,50,"0:05:00"),
 ("budget-bag","nemotron-ultra",False,50,"0:41:55"),
 ("easyrsa","particle-1",True,34,"0:26:30"),
 ("easyrsa","ernie-flash",False,50,"0:05:06"),
 ("tesvir","ernie-flash",True,21,"0:01:54"),
]
LATTICE = {"diamond-17","strange-gcd-11","strange-crt-12","alilbols","budget-bag","easyrsa","tesvir"}
# Extra runs NOT in the headline comparison (all with durations where recorded)
EXTRA = [
 ("reiwa-rot13","nemotron-super",False,50,"2:17:59"),
 ("alilbols","nemotron-super",True,12,"0:02:05"),
 ("strange-gcd-11","nemotron-super",False,25,"0:22:20"),
 ("greek-cipher","flint",False,25,"0:50:20"),
 ("alilbols","ling-flash",True,10,"0:12:06"),
 ("d3bdd","ernie-flash",False,50,"0:05:38"),
 ("random-shuffling","ernie-flash",False,50,"0:22:06"),
]
def secs(d):
    h,m,s = map(int,d.split(":")); return h*3600+m*60+s
