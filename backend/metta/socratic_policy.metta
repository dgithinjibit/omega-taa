; Phase 1 pedagogical action-selection prototype; this is not OpenPsi.
; Support requests are explicit UI input; no learner traits are inferred.

(= (edu-default-action $turn)
   (if (<= $turn 1)
       "question"
       (if (== $turn 2)
           "hint"
           "explain")))

(= (edu-demand-level $request $action $turn)
   (if (== $request $action)
       1.0
       (if (== $request "auto")
           (if (== (edu-default-action $turn) $action)
               0.8
               0.0)
           0.0)))

(= (edu-urge $level $target)
   (if (> $level $target)
       (- $level $target)
       0.0))

(= (edu-score $request $action $turn $target $strength)
   (* (edu-urge (edu-demand-level $request $action $turn) $target)
      $strength))

(= (edu-candidate $request $turn "question")
   (TeachingCandidate question ask-diagnostic-question invite-a-response
                      (edu-score $request "question" $turn 0.3 0.8)))
(= (edu-candidate $request $turn "hint")
   (TeachingCandidate hint offer-next-step-hint support-current-objective
                      (edu-score $request "hint" $turn 0.3 0.8)))
(= (edu-candidate $request $turn "worked_example")
   (TeachingCandidate worked-example offer-worked-example clarify-current-objective
                      (edu-score $request "worked_example" $turn 0.3 0.8)))
(= (edu-candidate $request $turn "explain")
   (TeachingCandidate explain explain-another-way support-current-objective
                      (edu-score $request "explain" $turn 0.3 0.8)))

(= (edu-candidate-score (TeachingCandidate $move $schematic $goal $score))
   $score)

(= (edu-prefer $left $right)
   (if (>= (edu-candidate-score $left) (edu-candidate-score $right))
       $left
       $right))

(= (edu-winner $request $turn)
   (edu-prefer
     (edu-prefer
       (edu-candidate $request $turn "question")
       (edu-candidate $request $turn "hint"))
     (edu-prefer
       (edu-candidate $request $turn "worked_example")
       (edu-candidate $request $turn "explain"))))

(= (edu-intent
      (TeachingCandidate $move $schematic $goal $score)
      $request $turn $curriculum-step)
   (TeachingIntent $move
                   $curriculum-step
                   $turn
                   (if (== $request "auto")
                       follow-session-scaffold
                       $schematic)
                   (if (== $request "auto")
                       maintain-session-scaffold
                       $goal)
                   $score
                   $request))

(= (edu-step $request $turn $curriculum-step)
   (edu-intent (edu-winner $request $turn)
               $request $turn $curriculum-step))
