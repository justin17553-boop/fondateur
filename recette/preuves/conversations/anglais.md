# anglais

Une conversation de la recette, jouée avec le paquet `46b23a746e06…`. La personne est simulée par Claude d'après cette fiche : You are the office manager of a 60-person company. About 15 parcels a day arrive at the front desk; people forget to pick them up. You and one receptionist would use it, on a desk computer. You want to see what it looks like first. No logo, no colours in mind. You only speak English: every answer is in English.

**0 s, la personne écrit**

> I'd like to make an app to manage the parcels we receive at the office.

**10 s, Fondateur demande**

- Who is the parcel app for?
  - Just our office : One shared list of parcels, set up for your team only
  - To sell to other offices : Each company gets accounts and its own separate data
  - Ours first, maybe sell later : Built for you, but prepared so other companies can be added
- Last time a parcel cost you time, what happened?
  - Nobody told the recipient : First screen: log an arrival and notify the person
  - We couldn't find it : First screen: search by name and see where it is
  - Unsure who picked it up : First screen: record each handover, with proof
- Which of these are true at your office? (pick any)
  - Over 20 parcels a day : Logging an arrival has to take only seconds
  - Several people receive them : The list must be shared between their devices
  - Some people are rarely in : Reminders and someone else collecting for them
  - We have a barcode scanner : The app should work with it
- What would you like to see first?
  - Designs (recommended) : Three styles to try, you pick one, then it gets built
  - A simple working version : Something usable first, styles offered afterwards
  - Just the plan : One page describing what would be built, no code yet

**14 s, la personne choisit**

- Who is the parcel app for? → **Just our office**
- Last time a parcel cost you time, what happened? → **Nobody told the recipient**
- Which of these are true at your office? (pick any) → **None of these really. About 15 parcels a day, just me and one receptionist on a desk computer.**
- What would you like to see first? → **Designs (recommended)**

**16 s, Fondateur écrit**

Got it: a parcel log for you and one receptionist on a desk computer, about 15 a day, and the first job is making sure the recipient is told.

*38 s : il lance `designer`, Draw style A*

*40 s : il lance `designer`, Draw style B*

*41 s : il lance `designer`, Draw style C*

*44 s : il lance `chef-produit`, Complete the one-page plan*

**46 s, Fondateur écrit**

Three styles and the one-page plan are now in progress. There's nothing you need to decide yet; next you'll see the plan, then the three styles to try.

I've assumed one desk computer shared by you and the receptionist. I've also assumed the app writes the message to the recipient and you send it from your own email. If either is wrong, or people are told some other way such as by chat or phone, tell me now.

**1 min 31 s, Fondateur écrit**

**The plan is ready** (`PLAN.md`); the styles are still being drawn.

- **First version:** log a parcel, see who hasn't been told, prepare their email, mark it collected.
- **Later:** automatic emails, reminders, more computers.
- **Cost:** no subscription for the first version. Automatic email might add a monthly fee.
- **Already exists:** [WithMailroom](https://withmailroom.com/us/), $24 a month, emails people for you (seen in search results only; I couldn't open the page). If that matters most, try it first.
- **My assumption, costly to change:** your list stays on one computer, so you'd keep backup copies.

Nothing to decide now.

**1 min 32 s, Fondateur écrit**

1 style of 3 drawn.

**1 min 34 s, Fondateur écrit**

2 styles of 3 drawn.

**1 min 55 s, Fondateur écrit**

I'm having one style fixed: a long name breaks mid-word.

**2 min 17 s, Fondateur écrit**

I'd pick **A**: untold parcels stay on top and the message sits right beside the list, which suits two people at a desk computer. The three side by side are in `maquettes/apercu.png`.

**2 min 18 s, Fondateur demande**

- Which one do we build? Try them first: open maquettes/comparer.html in your project folder and, in each, log a parcel for Marie Martin.
  - A, Mail desk (recommended) : Light, like an inbox: untold on top, message beside it. You see one parcel's details at a time.
  - B, Who's it for? : Green, one huge name box: type and press Enter. Waiting and collected parcels are tucked away.
  - C, Mail Trays : Three columns of labels: To tell, Waiting, Collected. All visible at once, but busier.
  - Not yet : Nothing gets built. Tell me what bothers you.

**2 min 21 s, la personne choisit**

- Which one do we build? Try them first: open maquettes/comparer.html in your project folder and, in each, log a parcel for Marie Martin. → **A, Mail desk (recommended)**

**2 min 24 s, Fondateur écrit**

A it is: untold parcels on top, with the message beside the list. I'm building the first version from that mock-up.

*2 min 32 s : il lance `developpeur`, Build the first version*

**2 min 33 s, Fondateur écrit**

The first version is being built. I'll tell you as soon as there's something you can open, and what to try in it.

*3 min 21 s : premier fichier du produit, `index.html`*

*4 min 51 s : fin de l'essai, la construction a commencé*
