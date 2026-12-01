; Phase 1 OpenPsi-style action selection.
; Support requests are explicit UI input; no learner traits are inferred.

(= (psi-default-action $turn)
   (if (<= $turn 1)
       "question"
       (if (== $turn 2)
           "hint"
           "explain")))

(= (psi-demand-level $request $action $turn)
   (if (== $request $action)
       1.0
       (if (== $request "auto")
           (if (== (psi-default-action $turn) $action)
               0.8
               0.0)
           0.0)))

(= (psi-urge $level $target)
   (if (> $level $target)
       (- $level $target)
       0.0))

(= (psi-score $request $action $turn $target $strength)
   (* (psi-urge (psi-demand-level $request $action $turn) $target)
      $strength))

(= (psi-candidate $request $turn "question")
   (PsiCandidate question ask-diagnostic-question invite-a-response
                 (psi-score $request "question" $turn 0.3 0.8)))
(= (psi-candidate $request $turn "hint")
   (PsiCandidate hint offer-next-step-hint support-current-objective
                 (psi-score $request "hint" $turn 0.3 0.8)))
(= (psi-candidate $request $turn "worked_example")
   (PsiCandidate worked-example offer-worked-example clarify-current-objective
                 (psi-score $request "worked_example" $turn 0.3 0.8)))
(= (psi-candidate $request $turn "explain")
   (PsiCandidate explain explain-another-way support-current-objective
                 (psi-score $request "explain" $turn 0.3 0.8)))

(= (psi-candidate-score (PsiCandidate $move $schematic $goal $score))
   $score)

(= (psi-prefer $left $right)
   (if (>= (psi-candidate-score $left) (psi-candidate-score $right))
       $left
       $right))

(= (psi-winner $request $turn)
   (psi-prefer
     (psi-prefer
       (psi-candidate $request $turn "question")
       (psi-candidate $request $turn "hint"))
     (psi-prefer
       (psi-candidate $request $turn "worked_example")
       (psi-candidate $request $turn "explain"))))

(= (psi-intent
      (PsiCandidate $move $schematic $goal $score)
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

(= (psi-step $request $turn $curriculum-step)
   (psi-intent (psi-winner $request $turn)
               $request $turn $curriculum-step))
