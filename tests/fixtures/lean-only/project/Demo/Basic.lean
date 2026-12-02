namespace Demo

/-- Addition of natural numbers is commutative. -/
theorem add_comm' (a b : Nat) : a + b = b + a := Nat.add_comm a b

/-- A custom assumption the project adds without proof. -/
axiom pow_bound : ∀ n : Nat, n < 2 ^ n

/-- Uses the custom axiom. -/
theorem five_lt_pow : 5 < 2 ^ 5 := pow_bound 5

/-- Checked by compiled native evaluation. -/
theorem pow_twenty : 2 ^ 20 = 1048576 := by native_decide

end Demo
