(= (socratic-move $turn)
   (if (<= $turn 1)
       question
       (if (== $turn 2)
           hint
           explain)))

(= (socratic-intent $turn $curriculum-step)
   (TeachingIntent (socratic-move $turn) $curriculum-step $turn))
