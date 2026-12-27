// The chapters of Arjuna's story, retold from the Mahabharata, and what people say.
import { PLACES as P } from './world.js';
/** Each step waits for one thing: go (reach a place), talk, ask (choose an answer), or do (a task the game watches). */
export const CHAPTERS = [
  { name: 'The eye of the bird', at: [-425, -148], steps: [
    { go: 'Walk to your teacher, Drona, by the sacred fire', at: [-431, -180], r: 6 },
    { who: 'drona', talk: [['Drona', 'Arjuna. Your brothers have all put down their bows. Now it is your turn.'], ['Drona', 'A small wooden bird sits in the banyan tree. Take your aim at it, and tell me what you see.']] },
    { who: 'drona', ask: 'What do you see, Arjuna?', options: ['The tree, the branch and the sky', 'You, my teacher, and my brothers', 'Only the eye of the bird'], right: 2, wrong: 'Then you are not ready to shoot. Look again.' },
    { who: 'drona', talk: [['Drona', 'Then let the arrow go.']] },
    { do: 'Shoot the bird in the banyan tree', task: 'bird', at: [-418.8, -176.4], how: 1 },
    { who: 'drona', talk: [['Drona', 'In all my years I have not taught another like you.'], ['Drona', 'I give you the Agni astra, the arrow of fire. Its strength is your tejas, your inner light. Use it only against those who do harm.'], ['Drona', 'Now ride to Panchala. King Drupada has set a test that no archer has passed.']], gift: 'agni' },
  ] },
  { name: 'Smoke on the road', at: [-425, -145], steps: [
    { do: 'Whistle for your horse and climb on', task: 'mount', how: 2 },
    { go: 'Ride down the road. Something is burning', at: [-190, -36], r: 34 },
    { do: 'Save the traders from the bandits', task: 'rescue', at: [-118, -61] },
    { who: 'trader', talk: [['The trader', 'They came out of the trees. Your guards held them, but not for long.'], ['Arjuna', 'Why here? This road was always safe.'], ['The trader', 'Every road was safe, once. Go on to Panchala, prince. King Drupada is asking for you.']] },
  ] },
  { name: 'The fish on the wheel', at: [262, 344], steps: [
    { go: 'Ride into the arena at Panchala', at: [428, 368], r: 13 },
    { who: 'drupada', talk: [['King Drupada', 'Welcome, archer. High on that pole a golden fish turns on a wheel.'], ['King Drupada', 'Kings have come from every land, and every one has missed. Strike the fish in the eye.'], ['Draupadi', 'Watch how it turns in the water below, and let your arrow go a moment early.']] },
    { do: 'Hit the eye of the turning fish', task: 'fish', at: [P.arena.x, P.arena.z], how: 3 },
    { who: 'draupadi', talk: [['King Drupada', 'The fish has fallen! Sound the conches!'], ['Draupadi', 'I have waited for an archer who looks before he shoots. This garland is yours.'], ['King Drupada', 'Take the Vayu astra too, the arrow of the wind. And hurry north: raiders are at the pastures of King Virata.']], gift: 'vayu' },
  ] },
  { name: "Virata's cattle", at: [352, 367], steps: [
    { do: 'Take the war chariot waiting north of the arena', task: 'chariot', at: 'chariot' },
    { go: 'Drive north to the pastures', at: [436, 62], r: 26 },
    { talk: [['Prince Uttara', 'They came at dawn, Arjuna! So many of them, and I am only one prince.'], ['Arjuna', 'Then hold the horses steady, Uttara. I will do the shooting.']] },
    { do: 'Drive off the raiders', task: 'raid', at: [430, -20] },
    { who: 'uttara', talk: [['Prince Uttara', 'They ran! Every cow is safe. I will tell everyone I helped.'], ['Arjuna', 'You held the reins, prince. That was help.'], ['Prince Uttara', 'My father sends you the Varuna astra, the arrow of water. It slows whoever it touches.']], gift: 'varuna' },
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
    { talk: [['Arjuna', 'Even the gods could not break this gate. Very well. Gandiva has not tried yet.']] },
    { do: 'Defeat the asuras of the fort', task: 'fort', at: [590, -462] },
    { talk: [['Arjuna', 'It is quiet now. My brothers will want to hear of this.']], time: 'dawn' },
    { cut: [-362, 300, 1.5708] },
    { who: 'yudhishthira', talk: [['Yudhishthira', 'You went out with one bow, brother, and the whole land sleeps easier.'], ['Arjuna', 'I had good teachers. One of them was dressed as a hunter.'], ['Yudhishthira', 'Rest here, or ride where you like. The land is open to you.']], end: true },
  ] },
];
export const ASTRAS = { agni: { name: 'Agni', say: 'Fire', cost: 40, col: 0xff6a1a, css: '#ff8a3c' }, vayu: { name: 'Vayu', say: 'Wind', cost: 30, col: 0xcfeaf4, css: '#d8f0f8' }, varuna: { name: 'Varuna', say: 'Water', cost: 40, col: 0x2f9be8, css: '#69bdf5' }, pashupata: { name: 'Pashupata', say: 'Light', cost: 100, col: 0xffe9a0, css: '#ffe9a0' } };
export const SAY = {
  help: ['Help! Prince Arjuna!', 'Please, somebody!', 'They want the grain. Let them take it!'], thanks: ['You came back for me. Thank you.', 'I can stand. Bless you, prince.', 'I thought that was the end.'], lost: ['Where did he go?', 'He was right here.', 'Look behind the rocks!', 'Come out, archer.'], trader: ['We will mend the cart. You have done enough.'],
  city: ['Pranam, Arjuna! The whole street saw you ride in.', 'The mangoes are sweet today. Take one, prince.', 'My son wants a bow now. Thank you very much.', 'Is it true you can shoot with both hands?', 'They say the palace floor looks like water. My uncle took off his sandals.', 'Mind the cows, prince. They were here first.'],
  wild: ['Bandits wait on the forest roads. Go carefully.', 'I heard a hunter lives on the white mountain.', 'Lotuses bloom where the land is quiet. I have seen a few glow.', 'The river is cold, but the bridge is far.'],
  hurt: ['Prince! That arrow is for enemies!', 'Is this dharma, Arjuna?', 'Look where you aim!'], drona: ['Practise, even on the days you do not want to.'], drupada: ['No one else will ever hit that fish.'], draupadi: ['Ride safely. And look before you shoot.'], uttara: ['I was not afraid. The horses were afraid.'], yudhishthira: ['Do what is right, even when it is slow.'], guard: ['All is calm, prince.', 'The gate stands open to you.'],
};
export const LOTUS = [[-266, 286], [-452, -214], [-196, 184], [-60, -78], [18, 470], [132, 300], [508, 402], [388, -58], [470, -196], [-118, -414], [92, -604], [560, -520]];
