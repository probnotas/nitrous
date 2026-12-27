// He plays standing up, so the table and the two speakers beside him stand taller here than they were built in Blender. The pictures of the room and of the synth still show them at their old height:
// whatever is looked up in a picture is looked up at the old place, and everything else, from the light to his hands, goes by the new one.
export const TABLE = .22, SPEAKERS = .33;   // how much taller, in metres
const grow = (by, foot, top) => y => by * Math.min(1, Math.max(0, (y - foot) / (top - foot)));
// how far up something goes that was at height y: the feet stay on the floor, the post (above the collar with the hoses), the stands and the cables get longer, and what stands on them moves in one piece
export const lift = { desk: grow(TABLE, .37, .71), speakers: grow(SPEAKERS, .02, .75) };
