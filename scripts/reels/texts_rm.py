"""Rumantsch Grischun. The sentences must match those in texts.py one by one. Button names are those of the app.

There is no voice for Rumantsch, so these videos have captions and music only.
"""

TRAINING = {
    "intro": "Bainvegni tar hash-turbo. El creescha summas da controlla per Vossas datotecas, e As di pli tard, sch'insatge ha midà. El funcziuna sut Windows, Linux e macOS. En las proximas minutas emprendais Vus a crear, verifitgar e purifitgar summas da controlla.",
    "what": "L'emprim in pled davart las summas da controlla. Ina summa da controlla è sco l'impronta digitala d'ina datoteca. Sche mo in sulet bustab mida, è l'impronta cumplettamain in'autra.",
    "win": "La fanestra ha quatter tabs: Hash, Verifitgar, Purifitgar e Parameters. Nus cumenzain cun Hash.",
    "hash1": "Cliccai sin «Agiuntar ordinatur», e tschernai l'ordinatur che Vus vulais proteger. Vus pudais er agiuntar singulas datotecas, u simplamain las trair en la fanestra.",
    "hash2": "hash-turbo emplenescha l'ordinatur da basa ed il num da la datoteca da sortida. La datoteca da hash vegn memorisada sper Voss ordinatur, che na vegn betg midà.",
    "hash3": "«Recursiv» cumpiglia tut ils sutordinaturs. E cun sendas relativas funcziuna la datoteca er, sche Vus copiais tut sin in auter disc.",
    "hash4": "Sut «Algoritmus» è SHA-256 ina buna tscherna. Sche Vus duvrais in auter, al chattais Vus en la glista.",
    "hash5": "Il format è GNU u BSD. GNU funcziuna cun programs currents, sco sha256sum. Ed il separatur da la senda scriva las sendas per Linux e macOS, u per Windows.",
    "hash6": "Cliccai ussa sin «Hash». Il resultat mussa ina lingia per mintga datoteca: l'emprim la summa da controlla, e lura la senda.",
    "hash7": "La datoteca da hash è gia memorisada. Cun «Avrir» la pudais Vus guardar en Voss editur.",
    "ver1": "In pau pli tard vulais Vus savair, sche tut è anc intact. Midai a «Verifitgar», cliccai sin «Chargiar datoteca da hash», e tschernai Vossa datoteca.",
    "ver2": "Il cuntegn cumpara a dretga. hash-turbo tschertga Vossas datotecas sper la datoteca da hash. Sch'ellas èn insanua auter, activai «Dir. da basa persunala», e tschernai l'ordinatur.",
    "ver3": "Cliccai ussa sin «Verifitgar». Mintga datoteca vegn legida danovamain, e cumparegliada cun sia summa da controlla. OK signifitga che la datoteca n'è betg midada.",
    "ver4": "Ma tge capita, sch'insatge va mal? Nus midain ina datoteca, stizzain in'autra, ed agiuntain ina nova.",
    "ver5": "Cliccai anc ina giada sin «Verifitgar». FAILED signifitga ch'il cuntegn ha midà. MISSING signifitga che la datoteca manca. E NEW signifitga ch'i na dat anc nagina summa da controlla per questa datoteca.",
    "ver6": "Mintga controlla scriva er in rapport. Cliccai sin «Avrir il rapport» per al leger, u al tegnai en Voss archiv.",
    "ver7": "Novas datotecas vegnan mo mussadas, sche «Reconuscher novas datotecas» è activà. Novas datotecas ordaifer l'ordinatur vegnan ignoradas, sche la datoteca da hash porta ses num. Deactivai «Ignorar novas datotecas ordaifer l'ordinatur» per vesair era quellas. Normalmain pudais Vus laschar questas opziuns sco ch'ellas èn.",
    "san1": "Datotecas da hash d'auters programs èn mintgatant in pau dischurdinadas. Per quai datti «Purifitgar». Chargiai la datoteca, gist sco avant.",
    "san2": "Questa ha lungas sendas da Windows, summas da controlla en bustabs gronds, ed ina lingia dubla.",
    "san3": "Tschernai il format da sortida, il separatur da la senda, e co che las summas vegnan scrittas. Vus pudais er zavrar las lingias tenor senda.",
    "san4": "«Allontanar prefix» stizza l'entschatta da mintga senda. E «Deduplicar» stizza las lingias dublas.",
    "san5": "Cliccai lura sin «Transformar». Il resultat vegn memorisà sco nova datoteca, e l'original resta sco ch'el è.",
    "set1": "En ils parameters tschernais Vus las valurs predefinidas: l'algoritmus, il modus da senda, il format da sortida ed il separatur da la senda.",
    "set2": "Il design po esser cler, stgir, u sco Voss sistem. E hash-turbo discurra tschintg linguas: englais, tudestg, franzos, talian e rumantsch.",
    "set3": "Pli giudim pudais Vus inditgar datotecas da sursiglir, sco Thumbs.db, u datotecas zuppadas. Scrivai in muster per lingia.",
    "cli1": "Preferis Vus il terminal? Las medemas funcziuns datti er sco cumonds. Il cumond hash creescha la datoteca, e verify la controllescha.",
    "cli2": "Sch'ina datoteca ha midà, è il code da sortida in. Uschia pon Voss scripts e Vossas copias da segirezza reagir.",
    "outro": "E quai è tut! hash-turbo è gratuit ed open source, per Windows, Linux e macOS. Il manual chattais Vus en il menu «Agid». Grazia per guardar, e tegnai quità da Vossas datotecas.",
}
REEL = {
    "hook": "Ina da questas datotecas è donnegiada. La chattais Vus?",
    "meet": "Quai è hash-turbo. El dat in'impronta digitala a mintga datoteca.",
    "hash": "Agiuntai in ordinatur, cliccai sin «Hash», e mintga datoteca survegn sia summa da controlla.",
    "verify": "Pli tard mussa in clic tge che ha midà, tge che manca, e tge ch'è nov.",
    "algo": "Tschernai tranter diesch algoritmus, da MD5 fin SHA-512, e BLAKE2.",
    "sanitize": "Avais Vus ina datoteca da hash dischurdinada? Purifitgar, zavrar e convertir, tut en in sulet pass.",
    "cli": "Preferis Vus il terminal? Duvrai las medemas funcziuns en Voss agens scripts.",
    "platforms": "Ed el funcziuna dapertut: da Windows, sur Linux, fin tar macOS.",
    "cta": "hash-turbo. Gratuit ed open source. Per savair che Vossas datotecas èn anc adina Vossas datotecas.",
}
CARDS = {
    "tagline": "Crear, verifitgar e purifitgar summas da controlla",
    "start": "Emprims pass",
    "invented": "Tut las datotecas en quest video èn inventadas. Ils temps da spetga èn scursanids.",
    "fingerprint": "In'impronta digitala per mintga datoteca",
    "free": "Gratuit ed open source, licenza MIT",
    "manual": "Manual: menu Agid",
    "demo": "Demo cun datotecas inventadas, temps da spetga scursanids",
    "damage": ("midà in bit", "stizzà", "agiuntà"),
    "words": ("Nus ans vesain a las 8", "Nus ans vesain a las 9"),
}
SPOKEN = {}
