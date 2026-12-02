import Demo.Basic

namespace Extra

/-- An unproved helper. -/
theorem helper (n : Nat) : n ≤ n * n := by sorry

/-- Depends on `helper`; its statement is weaker than `helper`'s. -/
theorem le_square_succ (n : Nat) : n ≤ n * n + 1 := Nat.le_succ_of_le (helper n)

end Extra
