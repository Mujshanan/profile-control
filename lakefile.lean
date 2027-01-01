import Lake
open Lake DSL

package «profile-control» where

require mathlib from git
  "https://github.com/leanprover-community/mathlib4" @ "v4.37.1"

lean_lib ProfileControl where
  srcDir := "lean"
