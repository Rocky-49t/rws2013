/** What the Ministry of Victory calls things, month by month. It starts out certain, begins to stutter in September, says sorry in October and please in November. In December it goes dark, and somebody who can count turns it on again. */
export interface Voice {
  /** Above the number. */ head: string; tick: string[]; /** What stands over an enemy, and over a vehicle. */ foe: string; veh: string;
  low: string[]; /** Health. */ life: string; goal: [done: string, lost: string, next: string]; chk: string; /** Now and then, when nothing happens. */ idle?: string[]; /** When one of ours falls. */ fell?: (n: number) => string; sorry?: string[];
  /** Title and line of the death screen, and the title of a failed and of a finished mission. */ dead: [string, string]; fail: string; won: string; zero: string; /** Plain words and true numbers. */ plain?: boolean;
}
const NOW: [string, string, string] = ['As predicted', 'Never happened', 'Your privilege'], ZERO = 'The Ministry has added two zeroes. You earned them.';
export const VOICES = {
  may: {
    head: 'VICTORY', foe: 'GUEST', veh: 'LOST TOURISTS', life: 'ENTHUSIASM', low: ['You are doing wonderfully', 'Pain is a foreign rumor', 'Bleeding has been declared a color'], goal: NOW, chk: 'PROGRESS RECORDED BY THE MINISTRY', dead: ['Promoted to martyr', 'You have won so hard that you are no longer needed'], fail: 'An administrative success', won: 'Another victory', zero: ZERO,
    tick: ['MORALE 114%', 'ENEMY LOSSES: ALL OF THEM', 'THE LEADER HAS SLEPT WELL', '67,000 ICBMS READY, THANK YOU FOR ASKING', 'WEATHER: PATRIOTIC', 'BREAD QUEUES SHORTENED BY REMOVING THE BREAD', 'TODAY IS A NATIONAL HOLIDAY. SO WAS YESTERDAY', 'IF YOU SEE A PROBLEM, YOU ARE FACING THE WRONG WAY', 'SMILING IS MANDATORY AND ALSO NATURAL', 'GEOGRAPHY MINISTER CONFIRMS: MORE OF IT IS OURS'],
  },
  /** By the end of June the paper has begun to admit things, one word at a time. */
  july: {
    head: 'VICTORY', foe: 'GUEST', veh: 'LOST TOURISTS', life: 'ENTHUSIASM', low: ['You are doing wonderfully', 'Pain is a foreign rumor', 'Bleeding has been declared a color'], goal: NOW, chk: 'PROGRESS RECORDED BY THE MINISTRY', dead: ['Volunteered for heaven', 'Your application was accepted'], fail: 'An administrative success', won: 'Another victory', zero: ZERO, fell: n => `Volunteers for heaven: ${n}`,
    tick: ['MORALE 113%', 'OUR ARMY IS SO FAST THAT THE FRONT CANNOT KEEP UP', 'THE ENEMY IS FOLLOWING US OUT OF ADMIRATION', 'THE WORD "RETREAT" HAS BEEN SPELLED WRONG AND MAY NOT BE USED', 'VOLUNTEERS FOR HEAVEN: MORE THAN YESTERDAY', 'THE LEADER HAS SLEPT, IT IS SAID', 'BREAD IS A STATE OF MIND', 'MINOR DISAGREEMENTS WITH REALITY WILL BE CORRECTED IN REALITY', 'RADIO COOKING HOUR: STONE SOUP, WITHOUT THE SOUP', 'PLEASE STOP WAVING AT THE AIRPLANES'],
  },
  /** The machine has started to stutter, and what stutters out is true. */
  september: {
    head: 'VICTORY', foe: 'RUMOR', veh: 'LARGE RUMOR', life: 'ENTHUSI', low: ['You are doing wonder', 'Pain is a foreign rumor. So is the hospital', 'Please bleed in the approved color'], goal: ['As predicted yesterday', 'It was never there', 'Your privil'], chk: 'PROGRESS RECORDED TWICE', dead: ['You are a rumor', 'Nobody has confirmed it'], fail: 'An administrative succ', won: 'Another victory, reportedly', zero: 'The Ministry has added two zeroes. One of them fell off.', fell: n => `Volunteers for heaven: ${n}, reportedly`,
    tick: ['MORALE 108%', 'WHAT YOU SEE IS A RUMOR. PLEASE DO NOT SPREAD IT BY LOOKING', 'THE FRONT IS EXACTLY WHERE IT WAS PRINTED', 'THIS LINE HAS BEEN CORR', 'MORALE 108%', 'MORALE 108%', 'THE LEADER HAS SLEPT, ACCORDING TO THE LEADER', 'BREAD: SEE TOMORROW', 'TOMORROW: SEE BREAD', 'RADIO COOKING HOUR: GRASS, THREE WAYS', 'THE MINISTRY HAS NEVER HEARD OF AUGUST'],
  },
  october: {
    head: 'VICTORY, SORRY', foe: 'CONFIRMED RUMOR', veh: 'SEVERAL RUMORS', life: 'PATIENCE', low: ['We are sorry about that', 'This should not have hurt. We apologize', 'Sorry. Help is a word we know'], goal: ['As we had hoped', 'We are sorry you saw that', 'If it is no trouble'], chk: 'PROGRESS RECORDED. SORRY FOR THE WAIT', dead: ['We apologize', 'This was not part of the plan. Neither was the plan'], fail: 'An administrative regret', won: 'We are sorry to report a victory', zero: 'The Ministry has added two zeroes. It is sorry about both.', fell: n => `Volunteers who were not asked: ${n}`,
    sorry: ['The Ministry is sorry', 'We regret this one', 'Sorry. He was good at cards'], idle: ['The Ministry apologizes for the silence', 'We are sorry about the soup', 'The Ministry regrets the word "tourists"', 'Sorry. Please carry on', 'The Ministry apologizes for the last apology'],
    tick: ['MORALE 101%', 'THE MINISTRY APOLOGIZES FOR YESTERDAY\'S WEATHER', 'SORRY ABOUT THE NOISE. THAT IS THE ENEMY, WHO IS NOT HERE', 'WE REGRET THAT THE BREAD IS SMALLER. PLEASE STAND CLOSER TO IT', 'CORRECTION: THE EASTERN FRONT IS IN THE EAST', 'THE LEADER HAS SLEPT. SOMEBODY SHOULD', 'RADIO COOKING HOUR IS CANCELED. THERE WAS ONLY ONE INGREDIENT', 'THE MINISTRY APOLOGIZES FOR THE LAST APOLOGY', 'SORRY'],
  },
  november: {
    head: 'VICTORY, PLEASE', foe: 'PLEASE GO HOME', veh: 'PLEASE DRIVE HOME', life: 'PLEASE', low: ['Please stay', 'Please do not go. There is nobody to replace you', 'Please sit down for a moment'], goal: ['Thank you', 'Please do not mind', 'Please'], chk: 'PLEASE REMEMBER THIS PLACE', dead: ['Please come back', 'There is nobody left who can write the letter'], fail: 'Please try again', won: 'Thank you', zero: 'The Ministry has added two zeroes. Please leave them there.', fell: n => `Chairs that are empty: ${n}`,
    idle: ['Please keep going', 'Is anybody reading this?', 'Please bring a candle', 'You have been very patient', 'Please don\'t turn us off'],
    tick: ['MORALE: PLEASE', 'PLEASE COME TO WORK', 'IF YOU CAN READ THIS, SOMEBODY PAID THE BILL. THANK YOU', 'PLEASE HOLD THE FRONT. IF THERE IS NO FRONT, PLEASE HOLD SOMETHING', 'PLEASE DO NOT ASK WHO IS LEFT', 'BREAD ON TUESDAY, IF THERE IS A TUESDAY', 'WE ARE STILL THE MINISTRY OF VICTORY, WE THINK', 'THE LEADER WILL SPEAK TODAY, TOMORROW AND IN ANY WEATHER', 'YOU HAVE BEEN VERY PATIENT'],
  },
  december: { plain: true, head: '', foe: '', veh: '', life: '', low: [], goal: ['Done', 'Not done', 'Next'], chk: 'CHECKPOINT', dead: ['Killed in action', 'Somebody has written down the name'], fail: 'Mission failed', won: 'Finished', zero: 'This number is correct.', tick: [] },
} satisfies Record<string, Voice>;
export type Period = Exclude<keyof typeof VOICES, 'may'>;
export const voiceOf = (p?: Period): Voice => VOICES[p ?? 'may'];
/** December's corrections: what the Ministry printed, and what somebody wrote behind it. */
const FIX: Record<string, [string, string][]> = {
  r10: [['TANKS IN SERVICE: 10,001', 'One.'], ['THERE ARE NO CIVILIANS ON HIGHWAY 6', 'There are about four thousand.'], ['EXPLOSIVES FOR THE BRIDGES: SIGNED FOR', 'They never arrived.'], ['THE SOUTH HAS DECIDED TO MOVE NORTH', 'It was not asked.'], ['IF YOU ARE ON HIGHWAY 6, PLEASE STOP BEING A CIVILIAN', 'Please let them through.']],
  r11: [['ELEVEN DIVISIONS ARE ON THEIR WAY', 'They are not.'], ['THE RAIN IS ON OUR SIDE', 'It is raining.'], ['EXIT FIVE IS CLOSED FOR VICTORY', 'Exit five is closed.'], ['PLEASE DON\'T COUNT THE DIVISIONS', 'Somebody did. It took a minute.'], ['THE BRIDGE IS UNBROKEN. PLEASE USE ANOTHER BRIDGE', 'The bridge is broken.']],
  r12: [['THE PALACE IS STANDING. SO ARE WE', 'Most of it. Nine of us.'], ['THE ARMED FORCES ARE IN THE KITCHEN', 'This one was true.'], ['TODAY\'S ORDER: HOLD', 'It is an old order.'], ['THERE IS NO DOOR', 'There is a door.'], ['PLEASE RETURN THE WAR AFTER USE', 'Yes.']],
};
const ALWAYS: [string, string][] = [['MORALE 114%', 'People are tired.'], ['VOLUNTEERS FOR HEAVEN: NONE', 'We have the names now.'], ['BREAD IS A STATE OF MIND', 'If you have bread, share it.'], ['THE ENEMY IS A RUMOR', 'They are real. So are you.']];
export const fixes = (id: string) => { const a = FIX[id] ?? [], l: [string, string][] = []; for (let i = 0; i < Math.max(a.length, ALWAYS.length); i++) { if (a[i]) l.push(a[i]); if (ALWAYS[i]) l.push(ALWAYS[i]); } return l; };
