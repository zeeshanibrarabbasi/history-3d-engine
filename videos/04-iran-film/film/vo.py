import json,numpy as np,soundfile as sf,re
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/yt/models/kokoro.onnx','/home/claude/yt/models/voices.bin')
# id, spoken line, pause after
L=[("nf","These are not fireworks.",1.9),
("hit","Barely a day into twenty twenty-seven, America and Israel hit Iran.",.45),
("ask","One night earlier, the American president was asked if this was coming. Nothing imminent, he said.",.35),
("dec","According to a US official, he decided that same evening.",.5),
("q1","So what changed?",.3),("q2","Who were they trying to kill?",.3),("q3","And why is the target they fear the most, still to come?",1.1),
("two","Around two in the morning, the first explosions were heard in Mashhad.",.25),
("teh","Then Tehran.",.2),("isf","Isfahan.",.2),("qom","Qom. More than a dozen places, Iranian state media said.",.5),
("b1","At least four American bombers had taken off long before, in secret.",.3),
("b2","They flew for more than fifteen hours to be there.",.6),
("c1","And over a small island in the Persian Gulf, a transport plane opened its door.",.7),
("c2","Out came the mother of all bombs.",4.6),
("m1","Nearly ten tonnes. It was only the second known time it has been used in war.",.5),
("m2","But that may not be the strike that matters most. That one fell on Mashhad.",.7),
("k1","The target, US officials say, was Iran's supreme leader himself. Mojtaba Khamenei.",.4),
("k2","His father held the same seat before him. He was killed in an airstrike, ten months ago.",.5),
("k3","Is the son alive? Trump put the odds that he is dead at fifty-fifty, maybe seventy-thirty. Nobody has confirmed it.",.7),
("p0","So how do you keep a night like this a secret?",.5),
("p1","Go back eleven days. On December the twenty-second, Israel's new prime minister, Gadi Eisenkot, sat down with Trump in Florida.",.35),
("p2","In public: nothing immediate. In private, Axios reports, they were discussing Iranian chemical weapons.",.45),
("p3","On the thirtieth, Trump's security team laid out the options. On the thirty-first, he spoke to Eisenkot again. And that evening, he decided.",.45),
("p4","Some of his own aides tried to change his mind. Saudi Arabia's crown prince phoned him, hours before the strikes, asking for dialogue.",.35),
("p5","By then, the bombers were almost certainly in the air.",.8),
("w1","Trump says he had to act. That Iran was preparing chemical attacks, and plotting to kill him.",.3),
("w2","The evidence has not been made public. Iran denies having such weapons.",.5),
("w3","So was this about chemical weapons? Or about something that nobody can find?",.9),
("u1","Four hundred and forty kilos of uranium. Enriched to sixty percent.",.4),
("u2","Push it a little further, and by the UN agency's own yardstick, it is enough for ten bombs.",.5),
("u3","Inspectors last had a firm grip on it in June of twenty twenty-five. Then America bombed Iran's nuclear sites. The doors closed. And the trail went cold.",.6),
("u4","The head of the agency says it is probably still inside Iran. He cannot say where.",.4),
("u5","Iran insists its programme is peaceful. There is no public proof that it ever built a bomb.",.5),
("u6","But Israel has a suspicion. And it points to one place.",.6),
("n1","This mountain.",.8),
("n2","It stands two kilometres from Natanz, the heart of Iran's nuclear programme. The world calls it Pickaxe.",.4),
("n3","Iran began digging here in twenty twenty. Inspectors have never been inside. Ask Iran's nuclear chief what it is, and he says: just a mountain.",.6),
("n4","The tunnels are thought to lie eighty to a hundred metres down. Under granite.",.6),
("g1","Now look at America's best tool for the job. Thirty thousand pounds. It can reportedly dig down about sixty.",.9),
("g2","That gap is the whole story.",.8),
("g3","Because if no bomb can reach the room, you can only bury the doors. Or send soldiers through them.",.5),
("g4","Iran has thought of that too. In December, satellites saw piles of earth going up, wherever a helicopter could land.",.5),
("g5","Some reports say the mountain was hit last night. But hours later, Trump spoke of it as something still to come. Highly likely, he said.",.7),
("r1","And Iran is not waiting.",.5),
("r2","Missiles went up towards Israel, wave after wave. Saudi Arabia says it shot down five. Kuwait's air defences went into action.",.5),
("r3","And Iran still holds the one weapon that reaches everybody. This strait.",.4),
("r4","Before the war, about a fifth of the world's oil and gas passed through here. In December, eight tankers were hit in a single day.",.4),
("r5","Oil had already jumped to ninety dollars before the first bomb fell.",.7),
("y1","So why now?",.5),
("y2","Look at the calendar. On Sunday, foreign ministers from five countries were due in Tehran, to talk.",.3),
("y3","And in Washington, a new Congress is about to take its seats, led by a party that wants to end this war.",.35),
("y4","The president gives a different reason. We can only show you the dates.",.9),
("z1","From here, there are three roads.",.4),
("z2","The doors are buried, and nobody ever checks what is behind them.",.4),
("z3","Soldiers go in.",.5),
("z4","Or there is a deal, and the inspectors walk back through the door.",.5),
("z5","Only one of those ends with somebody counting those four hundred and forty kilos.",.9),
("e1","You can bomb a city. You can bomb a leader. You can even bomb a mountain.",.8),
("e2","But how do you bomb something you cannot find?",3.2)]
sr=24000;t=.55;buf=[np.zeros(int(t*sr))];T=[]
for i,l,g in L:
    s=l.replace('Khamenei','Khamenay').replace('Eisenkot','Aizenkot').replace('Natanz','Natanz').replace('Qom','Kohm').replace('Axios','Axeeos')
    a,sr=k.create(s,voice='bm_george',speed=1.04,lang='en-gb');nz=np.where(abs(a)>.01)[0];a=a[max(0,nz[0]-300):nz[-1]+1400]
    T.append(dict(id=i,a=round(t,3),b=round(t+len(a)/sr,3),s=l));buf+=[a,np.zeros(int(g*sr))];t+=len(a)/sr+g
v=np.concatenate(buf);sf.write('film/vo.wav',v,sr);json.dump(dict(L=T,D=round(len(v)/sr,2)),open('film/t.json','w'))
for x in T:print(x['a'],x['b'],x['id'],end=' | ')
print('\nD',len(v)/sr)
