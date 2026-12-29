// The chapters of Arjuna's story, retold from the Mahabharata, and what people say.
import { PLACES as P } from './world.js'; import { SPOTS } from './trials.js'; import { DEEDS } from './deeds.js';
/** Each step waits for one thing: go (reach a place), talk, ask (choose an answer), or do (a task the game watches). */
export const CHAPTERS = [
  { name: 'The eye of the bird', at: [-425, -148], steps: [
    { go: 'Walk to your teacher, Drona, by the sacred fire', at: [-431, -180], r: 6 },
    { who: 'drona', talk: [['Drona', 'Arjuna. Your brothers have all put down their bows. Now it is your turn.'], ['Drona', 'That is a plain wooden bow in your hand. It is enough. The arrow follows the eye, not the bow.'], ['Drona', 'On the bare branch of the banyan tree sits an owl. I carved it myself, feather by feather, and even the crows are fooled. Take your aim at it, and tell me what you see.']] },
    { who: 'drona', ask: 'What do you see, Arjuna?', options: ['The tree, the branch and the sky', 'You, my teacher, and my brothers', 'Only the eye of the bird'], right: 2, wrong: 'Then you are not ready to shoot. Look again.' },
    { who: 'drona', talk: [['Drona', 'Then let the arrow go.']] },
    { do: 'Shoot the carved owl in the eye', task: 'bird', at: [-421.8, -163.8], how: 1 },
    { who: 'drona', talk: [['Drona', 'You have the eye. But an archer who stays on the ground sees only half the world.'], ['Drona', 'Climb the old wall by the trees, and ring the bell on top of it.']] },
    { do: 'Climb the old wall and ring the bell', task: 'bell', at: [-462, -166], how: 4 },
    { go: 'Go back to Drona', at: [-431, -180], r: 7 },
    { who: 'drona', talk: [['Drona', 'I heard it from here. Good. Now your real training begins.'], ['Drona', 'An enemy does not hang still like an owl. Break every pot while it swings, and stay behind the rope.']] },
    { do: 'Break the swinging pots (optional)', task: 'pots', how: 6 },
    { who: 'drona', near: 1, won: 1, talk: [['Drona', 'Every pot! Your hand is quick. Is your mind?']] },
    { who: 'drona', near: 1, talk: [['Drona', 'Now listen well. These five bells will sing to you. Listen, and answer with your arrows in the same order.']] },
    { do: 'Answer the song of the bells', task: 'song', how: 7 },
    { who: 'drona', near: 1, talk: [['Drona', 'You eat in the dark, Arjuna, and your hand still finds your mouth. So why should an arrow need light?'], ['Drona', 'Come back when the sun is down. Shoot at what you hear.']] },
    { do: 'Shoot the ringing bell in the dark', task: 'dark', how: 8, time: 'night' },
    { who: 'drona', near: 1, time: 'dawn', talk: [['Drona', 'I have nothing more to teach you about aim.'], ['Arjuna', 'Teacher, someone else is shooting behind the huts. I heard the string all night.'], ['Drona', 'Then go and see who it is.']] },
    { go: 'Find the other archer behind the huts', at: [-441, -228], r: 5.5 },
    { who: 'eklavya', talk: [['Eklavya', 'Prince Arjuna. I am Eklavya, from the forest. No one would teach me, so I made a teacher out of clay.'], ['Arjuna', 'You learned all this from a statue?'], ['Eklavya', 'From the statue, and from ten thousand arrows. Shall we see who is faster? One pot in the air, two bows.']] },
    { do: 'Beat Eklavya to the flying pots (optional)', task: 'contest', how: 9 },
    { who: 'eklavya', won: 1, talk: [['Eklavya', 'You won, prince. But you had to work for it.'], ['Arjuna', 'I have never had to shoot so fast. You are the best I have met, Eklavya, and I will tell everyone so.'], ['Eklavya', 'Then we are brothers of the bow. Go well.']] },
    { go: 'Go back to Drona', at: [-431, -180], r: 7 },
    { who: 'drona', talk: [['Drona', 'So you have met Eklavya. Remember this day: there is always another archer. In all my years I have not taught another like you.'], ['Drona', 'I give you the Agni astra, the arrow of fire. Its strength is your tejas, your inner light. Use it only against those who do harm.'], ['Drona', 'Now ride to Panchala. King Drupada has set a test that no archer has passed.']], gift: 'agni' },
  ] },
  { name: 'Smoke on the road', at: [-425, -145], steps: [
    { do: 'Whistle for your horse and climb on', task: 'mount', how: 2, small: 1 },
    { go: 'Ride down the road. Something is burning', at: [-190, -36], r: 34 },
    { do: 'Save the traders from the bandits', task: 'rescue', at: [-118, -61] },
    { who: 'trader', talk: [['The trader', 'They came out of the trees. Your guards held them, but not for long.'], ['Arjuna', 'Why here? This road was always safe.'], ['The trader', 'Every road was safe, once. Go on to Panchala, prince. King Drupada is asking for you.'], ['The trader', 'Take this with you. My father guarded these roads, and he laid two arrows on one string. See, like this.']], gift: 'twin' },
    { talk: [['The trader', 'Look, on the road! Two of them are running off with our gold!'], ['Arjuna', 'If I stop one, the other will run for his life. So I will stop them both.']] },
    { do: 'Stop both thieves before they get away', task: 'thieves', at: [-86, -56], how: 5 },
    { talk: [['The trader', 'You brought it all back! But there are more of them along this road, and we have one cart left.'], ['Arjuna', 'Then I will walk beside it. Stay close to the wheels, whatever happens.']] },
    { do: "Guard the traders' cart to the bridge road", task: 'cart', how: 11 },
    { talk: [['The trader', 'From here the road is open. We will tell everyone who walked beside us.'], ['Arjuna', 'Three attacks on one small cart. Someone is giving these bandits orders.']] },
  ] },
  { name: 'The fish on the wheel', at: [262, 344], steps: [
    { go: 'Ride into the arena at Panchala', at: [428, 368], r: 13 },
    { who: 'drupada', talk: [['King Drupada', 'Welcome, archer. High on that pole a golden fish turns on a wheel.'], ['King Drupada', 'Kings have come from every land, and every one has missed. Strike the fish in the eye.'], ['Draupadi', 'Watch how it turns in the water below, and let your arrow go a moment early.']] },
    { do: 'Hit the eye of the turning fish', task: 'fish', at: [P.arena.x, P.arena.z], how: 3 },
    { who: 'draupadi', talk: [['King Drupada', 'The fish has fallen! Sound the conches!'], ['Draupadi', 'I have waited for an archer who looks before he shoots. This garland is yours.'], ['King Drupada', 'Take the Vayu astra too, the arrow of the wind. And hurry north: raiders are at the pastures of King Virata.']], gift: 'vayu' },
    { who: 'karna', near: 1, talk: [['Karna', 'One fish on a wheel, and they blow conches for you. I am Karna. I can do everything you did today, and do it better.'], ['Arjuna', 'Then show me. I do not turn away from a fair match.'], ['Karna', 'Five lamps for you, five for me. Whoever sits in the dark first has lost. My arrows carry the light of the sun, prince. Stop them if you can.']] },
    { do: "Put out Karna's lamps before he puts out yours (optional)", task: 'karna', how: 10 },
    { who: 'karna', won: 1, near: 1, talk: [['Karna', 'So. There is one man on this earth who can stand against me.'], ['Arjuna', 'You shoot like the sun itself, Karna. I wish we stood on the same side.'], ['Karna', 'We do not. But I will remember that you said it.']] },
    { do: 'Free the prisoners on the north road', task: 'camp', at: [462, 210] },
    { talk: [['A prisoner', 'They were taking us to the raiders in the pastures. There are far more of them there.'], ['Arjuna', 'Go to Panchala, all of you. The gates are open. I will see to the raiders.'], ['A prisoner', 'Prince, behind you! That is Vakra himself!']] },
    { do: 'Defeat Vakra, the bandit commander', task: 'vakra', how: 12 },
    { talk: [['Arjuna', 'A black iron arrowhead in his belt. No smith in this land makes such a thing.'], ['A prisoner', 'All their leaders carry one. They get them from the black fort in the north.']] },
  ] },
  { name: "Virata's cattle", at: [352, 367], steps: [
    { talk: [['A rider of Virata', 'Prince Arjuna! The raiders at our pastures never leave their horses. An archer on foot cannot catch them.'], ['Arjuna', 'Then I will learn to shoot from the saddle on the way. Put your water pots on the posts along the road.']] },
    { do: 'Break the pots from the saddle (optional)', task: 'saddle', how: 13 },
    { go: 'Ride north to the pastures', at: [436, 62], r: 26 },
    { talk: [['Prince Uttara', 'They came at dawn, Arjuna! So many of them, and I am only one prince.'], ['Arjuna', 'Then stay behind me, Uttara. There are many of them, so I will send many arrows.']], gift: 'many' },
    { do: 'Drive off the raiders', task: 'raid', at: [430, -20] },
    { who: 'uttara', talk: [['Prince Uttara', 'They ran! Every cow is safe. I will tell everyone I helped.'], ['Arjuna', 'You stood your ground, prince. That was help.'], ['Prince Uttara', 'My father sends you the Varuna astra, the arrow of water. It slows whoever it touches.']], gift: 'varuna' },
    { who: 'uttara', talk: [['Prince Uttara', 'And there is this. I climbed the old shami tree and found a bow wrapped in hide. It shines like the sun, and not one of us can bend it.'], ['Arjuna', 'Gandiva. I have waited a long time to hold it.']], gift: 'gandiva' },
    { talk: [['Prince Uttara', 'Look there! One of them is riding for the black fort, with a message in his bag!'], ['Arjuna', 'He must not deliver it. Come, my friend, run!']] },
    { do: 'Catch the rider before he reaches the black fort', task: 'chase', how: 14 },
    { talk: [['Arjuna', 'The same black arrowhead, pressed into the seal. So the fort commands them all.']] },
    { cut: [424, -34, 1.57] },
    { talk: [['Prince Uttara', 'You are back, and just in time! Another one got away on a fast horse! If he reaches the white mountain, they will close the road.'], ['Arjuna', 'Then I will be there before him.']] },
    { do: 'Gallop along the river road before time runs out', task: 'race', at: [330, -20] },
  ] },
  { name: 'The hunter of Indrakila', at: [330, -20], steps: [
    { cut: [-110, -398, -.94] },
    { go: 'Follow the road to the top of Mount Indrakila', at: [58, -589], r: 12 },
    { talk: [['Arjuna', 'I will stay on this peak until I am worthy of the greatest astra of all.'], ['Arjuna', 'What was that sound? Something heavy is coming through the snow.']] },
    { do: 'Stop the charging boar', task: 'boar', at: 'boar' },
    { who: 'hunter', talk: [['The hunter', 'Leave that boar, prince. My arrow reached it first.'], ['Arjuna', 'We both know whose arrow it was. If you want it, take up your bow.'], ['The hunter', 'Gladly.']] },
    { do: 'Hold your ground against the hunter', task: 'hunter', at: 'hunter' },
    { who: 'hunter', talk: [['Arjuna', 'Every arrow I shoot falls at your feet like a flower. You are no hunter. Mahadeva, forgive me.'], ['Mahadeva', 'There is nothing to forgive. I came to see your heart, and it did not run.'], ['Mahadeva', 'Take the Pashupata astra. It can end a world, so you will use it seldom.']], gift: 'pashupata' },
  ] },
  { name: 'The fort in the dark', at: [50, -574], time: 'night', steps: [
    { cut: [500, -262, -.47] },
    { go: 'Ride up to the black fort of the Nivatakavachas', at: [586, -418], r: 18 },
    { talk: [['Arjuna', 'Even the gods could not break this gate. Very well. I will not break it. I will go over the wall and open it from inside.']] },
    { do: 'Climb the wall beside the gate', task: 'climb', at: [562.4, -432.8], how: 4 },
    { do: 'Climb down inside and open the gate', task: 'gate', at: [580.5, -440], small: 1 },
    { do: 'Defeat the asuras of the fort', task: 'fort', at: [590, -462] },
    { talk: [['Arjuna', 'It is quiet now. My brothers will want to hear of this.']], time: 'dawn' },
    { cut: [-362, 300, 1.5708] },
    { who: 'yudhishthira', talk: [['Yudhishthira', 'You went out with one bow, brother, and the whole land sleeps easier.'], ['Arjuna', 'I had good teachers. One of them was dressed as a hunter.'], ['Yudhishthira', 'Rest here, or ride where you like. The land is open to you.']], end: true },
  ] },
];
export const ASTRAS = { agni: { name: 'Agni', say: 'Fire', cost: 40, col: 0xff6a1a, css: '#ff8a3c' }, vayu: { name: 'Vayu', say: 'Wind', cost: 30, col: 0xcfeaf4, css: '#d8f0f8' }, varuna: { name: 'Varuna', say: 'Water', cost: 40, col: 0x2f9be8, css: '#69bdf5' }, pashupata: { name: 'Pashupata', say: 'Light', cost: 100, col: 0xffe9a0, css: '#ffe9a0' } };
/** The river road, light by light, and the seconds he has once he passes the first. */
export const RACE = [[330, -20], [285, -20], [232, -22], [180, -27], [122, -33], [60, -40], [-30, -50]], RACE_TIME = 26;
/** What stands on that road: kind, metres along it, metres to the side (and height, for the golden lights). */
export const COURSE = [['orb', 18, 0], ['orb', 26, 0], ['orb', 34, 0], ['log', 62, 0], ['orb', 62, 0, 2.6], ['cart', 108, 1.9], ['orb', 108, -2], ['rock', 142, -1.9], ['orb', 142, 2], ['cart', 176, 1.8], ['orb', 176, -2], ['rock', 236, -1.7], ['orb', 236, 2.1], ['log', 262, 0], ['orb', 262, 0, 2.6], ['log', 291, 0], ['orb', 291, 0, 2.6], ['rock', 314, 1.8], ['orb', 314, -2], ['log', 338, 0], ['orb', 338, 0, 2.6]];
/** What Arjuna learns besides the astras. n: arrows on the string, cost: tejas for each such shot. */
export const SKILLS = { twin: { name: 'Two arrows at once', n: 2, cost: 10, col: 0xffd58a, how: ['Press T, then shoot', 'Tap Arrows, then shoot'] }, many: { name: 'Many arrows at once', n: 5, cost: 35, col: 0xffb04a, how: ['Press T until it says five, then shoot', 'Tap Arrows until it says five, then shoot'] }, gandiva: { name: 'Gandiva', col: 0xffc23c, how: ['The great bow: it draws faster and strikes harder', 'The great bow: it draws faster and strikes harder'] } };
export const SAY = {
  help: ['Help! Prince Arjuna!', 'Please, somebody!', 'They want the grain. Let them take it!'], thanks: ['You came back for me. Thank you.', 'I can stand. Bless you, prince.', 'I thought that was the end.'], lost: ['Where did he go?', 'He was right here.', 'Look behind the rocks!', 'Come out, archer.'], trader: ['We will mend the cart. You have done enough.'],
  city: ['Pranam, Arjuna! The whole street saw you ride in.', 'The mangoes are sweet today. Take one, prince.', 'My son wants a bow now. Thank you very much.', 'Is it true you can shoot with both hands?', 'They say the palace floor looks like water. My uncle took off his sandals.', 'Mind the cows, prince. They were here first.'],
  wild: ['Bandits wait on the forest roads. Go carefully.', 'I heard a hunter lives on the white mountain.', 'Lotuses bloom where the land is quiet. I have seen a few glow.', 'The river is cold, but the bridge is far.'],
  hurt: ['Prince! That arrow is for enemies!', 'Is this dharma, Arjuna?', 'Look where you aim!'], drona: ['Practise, even on the days you do not want to.'], drupada: ['No one else will ever hit that fish.'], draupadi: ['Ride safely. And look before you shoot.'], karna: ['The sun rises for everyone, prince. Even for a charioteer\'s son.'], eklavya: ['The clay teacher never praises me. That is why I practise.'], uttara: ['I was not afraid. The horses were afraid.'], yudhishthira: ['Do what is right, even when it is slow.'], guard: ['All is calm, prince.', 'The gate stands open to you.'],
};
export const LOTUS = [[-266, 286], [-452, -214], [-196, 184], [-60, -78], [18, 470], [132, 300], [508, 402], [388, -58], [470, -196], [-118, -414], [92, -604], [560, -520]];
/** The screen shown when Arjuna earns something: what it does, and how to use it (with a keyboard, on a phone). # is the number of the astra. */
export const ABOUT = {
  agni: { kind: 'New divine arrow', name: 'Agni, the arrow of fire', does: 'It bursts into flame and burns every enemy near the place it lands.', use: ['Press #, then shoot. It takes 40 tejas from the gold bar.', 'Tap Astra until it says Agni, then shoot. It takes 40 tejas from the gold bar.'] },
  twin: { kind: 'New skill', name: 'Two arrows at once', does: 'One shot sends two arrows, at two different enemies if two are in view.', use: ['Press T until it says two, then shoot. Gold diamonds show who will be hit.', 'Tap Arrows until it says 2, then shoot. Gold diamonds show who will be hit.'] },
  vayu: { kind: 'New divine arrow', name: 'Vayu, the arrow of wind', does: 'It throws every enemy near it into the air and leaves them dazed.', use: ['Press #, then shoot. It takes 30 tejas. Best when they crowd around you.', 'Tap Astra until it says Vayu, then shoot. It takes 30 tejas. Best when they crowd around you.'] },
  many: { kind: 'New skill', name: 'Many arrows at once', does: 'One shot sends five arrows, at up to five different enemies.', use: ['Press T until it says five, then shoot. Each shot takes 35 tejas.', 'Tap Arrows until it says 5, then shoot. Each shot takes 35 tejas.'] },
  varuna: { kind: 'New divine arrow', name: 'Varuna, the arrow of water', does: 'A wave spreads from it and slows down every enemy it touches.', use: ['Press #, then shoot. It takes 40 tejas. Use it on fast enemies.', 'Tap Astra until it says Varuna, then shoot. It takes 40 tejas. Use it on fast enemies.'] },
  gandiva: { kind: 'New bow', name: 'Gandiva, the great bow', does: 'It draws faster, shoots faster and hits about a third harder than the plain bow.', use: ['It is already in your hand. Shoot as you always do.', 'It is already in your hand. Shoot as you always do.'] },
  pashupata: { kind: 'New divine arrow', name: 'Pashupata, the arrow of light', does: 'The strongest of all. A pillar of light strikes every enemy for a long way around.', use: ['Press #, then shoot. It takes the whole gold bar, so save it.', 'Tap Astra until it says Pashupata, then shoot. It takes the whole gold bar, so save it.'] },
};
/** Where each task begins when it is picked from the testing page: x, z, facing. */
export const STARTS = { ...SPOTS, ...DEEDS, bird: [-431, -181, 0], bell: [-446, -172, 1.4], mount: [-425, -145, 0], rescue: [-160, -48, -1.3], thieves: [-104, -56, -1.6], fish: [428, 368, -1.57], camp: [448, 246, -.4], raid: [436, 45, 0], race: [352, -20, 1.5708], boar: [58, -589, -1.2], hunter: [58, -589, -1.2], climb: [562.4, -426, -.45], gate: [568, -441, -1.5], fort: [590, -441, 0] };
