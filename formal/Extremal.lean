-- Adapted from Carlo Corti, A006622, Core622 and Five.
import Std
set_option autoImplicit false
namespace A006625

/-- Selections preserve order and use positions without replacement. -/
def pick {α : Type} : Nat → List α → List (List α)
  | 0, _ => [[]]
  | _+1, [] => []
  | k+1, x::xs => ((pick k xs).map (x :: ·)) ++ pick (k+1) xs

theorem mem_pick {α : Type} {x y : List α} {n : Nat} :
    x ∈ pick n y ↔ x.Sublist y ∧ x.length = n := by
  induction y generalizing x n with
  | nil =>
    cases n <;> cases x <;> simp [pick]
  | cons a y ih =>
    cases n with
    | zero => cases x <;> simp [pick]
    | succ k =>
      rw [pick, List.mem_append, List.mem_map]
      constructor
      · rintro (⟨z,h,rfl⟩|h)
        · obtain ⟨hs,hl⟩ := ih.mp h
          exact ⟨hs.cons_cons a, by simp [hl]⟩
        · exact ⟨(ih.mp h).1.cons a, (ih.mp h).2⟩
      · rintro ⟨hs,hl⟩
        cases hs with
        | cons _ h => exact Or.inr (ih.mpr ⟨h,hl⟩)
        | cons_cons _ h => exact Or.inl ⟨_,ih.mpr ⟨h,by simpa using hl⟩,rfl⟩

abbrev Row := List Nat
abbrev Rows := List Row
def common (t : Rows) : Nat :=
  match t with
  | [a,b,c] => (a.filter fun j => b.contains j && c.contains j).length
  | _ => 0

def cap (k : Nat) (r : Rows) := (pick 3 r).all fun t => decide (common t ≤ k)

theorem cap_iff {k : Nat} {r : Rows} :
    cap k r = true ↔ ∀ t : Rows, t.Sublist r → t.length = 3 → common t ≤ k := by
  simp [cap, List.all_eq_true, mem_pick]

theorem restrict {k : Nat} {x y : Rows} (h : cap k y = true) (s : x.Sublist y) :
    cap k x = true :=
  cap_iff.mpr fun t ht => cap_iff.mp h t (ht.trans s)



-- Edges 01,02,03,04,12,13,14,23,24,34 in lexicographic order.
def edges := List.range 10
def stars : Rows := [[0,1,2,3],[0,4,5,6],[1,4,7,8],[2,5,7,9],[3,6,8,9]]
def comp (s : Row) := edges.filter fun e => !s.contains e
def cycles := (pick 5 edges).filter fun c =>
  stars.all fun s => (s.filter fun e => c.contains e).length == 2
def omitted : Row := [0,2,4,8,9]
def second : Row := [0,2,6,7,8]
def family : Rows := stars.map comp ++ cycles.filter fun c => c != omitted && c != comp omitted && c != second && c != comp second
def good (k : Nat) := (pick k family).filter (cap 1)

set_option maxHeartbeats 4000000
theorem shape : cycles.length = 12 ∧ omitted ∈ cycles ∧ comp omitted ∈ cycles ∧
    second ∈ cycles ∧ comp second ∈ cycles ∧ family.length = 13 ∧ family.Nodup ∧
    (∀ r ∈ family, r.Nodup ∧ ∀ j ∈ r, j < 10) := by decide +kernel
theorem five_count : (good 5).length = 5 := by decide +kernel
theorem positive : (good 5).all (fun r => !(cap 0 r)) = true := by decide +kernel
theorem six_empty : good 6 = [] := by decide +kernel

def witness : Rows := [[0, 1, 2, 3, 4, 5, 9, 10, 11, 15], 
  [0, 1, 2, 6, 7, 9, 10, 12, 13], 
  [0, 1, 3, 6, 8, 9, 11, 12, 14], 
  [0, 1, 4, 7, 8, 10, 11, 13, 14], 
  [2, 3, 5, 6, 7, 10, 11, 13, 14], 
  [2, 4, 5, 7, 8, 9, 11, 12, 14], 
  [3, 4, 5, 6, 8, 9, 10, 12, 13], 
  [0, 2, 3, 7, 8, 9, 13, 14, 15], 
  [0, 2, 4, 6, 8, 10, 12, 14, 15], 
  [0, 3, 4, 6, 7, 11, 12, 13, 15], 
  [0, 5, 6, 7, 8, 9, 10, 11, 15], 
  [1, 2, 5, 6, 8, 11, 12, 13, 15], 
  [1, 3, 5, 7, 8, 10, 12, 14, 15], 
  [1, 4, 5, 6, 7, 9, 13, 14, 15]]
theorem lower : witness.length = 14 ∧ (∀ r ∈ witness, r.Nodup ∧ ∀ j ∈ r, j < 16) ∧
    (witness.map List.length).sum = 127 ∧ cap 3 witness = true := by decide +kernel
#print axioms mem_pick
#print axioms cap_iff
#print axioms restrict
#print axioms shape
#print axioms five_count
#print axioms positive
#print axioms six_empty
#print axioms lower

-- Post-review checks of the printed representative and the extremal base.
def printed : Rows := [[4, 5, 6, 7, 8, 9],
  [1, 2, 3, 7, 8, 9],
  [0, 2, 3, 5, 6, 9],
  [0, 1, 3, 4, 6, 8],
  [0, 1, 2, 4, 5, 7],
  [0, 1, 5, 8, 9],
  [0, 1, 6, 7, 9],
  [0, 3, 4, 7, 9],
  [0, 3, 5, 7, 8],
  [1, 2, 4, 6, 9],
  [1, 2, 5, 6, 8],
  [2, 3, 4, 5, 8],
  [2, 3, 4, 6, 7]]
theorem order625 : family = printed := by decide +kernel
theorem sizes625 : family.map List.length = [6,6,6,6,6,5,5,5,5,5,5,5,5] ∧
    edges.all (fun e => ((family.drop 5).filter (fun r => r.contains e)).length == 4) = true := by
  decide +kernel
def exceptional : Rows := [[0,1,2,3,4], [1,2,6,8,10], [1,4,5,7,11], [2,3,5,9,11], [3,4,8,10,12]]
theorem listed625 : good 5 = exceptional.map (fun s => s.map (fun i => family[i]!)) := by
  decide +kernel
def base : Rows := [[0, 1, 2, 3, 4, 5, 6, 7, 8],
  [0, 1, 2, 3, 4, 9, 10, 11, 12],
  [0, 1, 2, 5, 6, 9, 10, 13, 14],
  [0, 1, 2, 7, 8, 11, 12, 13, 14],
  [0, 3, 4, 5, 7, 9, 11, 13, 14],
  [0, 3, 4, 6, 8, 10, 12, 13, 14],
  [1, 3, 5, 6, 7, 10, 11, 12, 13],
  [1, 4, 5, 7, 8, 9, 10, 12, 14],
  [2, 3, 6, 7, 8, 9, 10, 11, 14],
  [0, 2, 4, 5, 8, 10, 11, 13],
  [0, 2, 4, 6, 7, 9, 12, 13],
  [1, 2, 3, 5, 8, 9, 12, 13],
  [1, 4, 6, 8, 9, 11, 13, 14],
  [2, 3, 4, 5, 6, 11, 12, 14]]
theorem base625 : base.length = 14 ∧ (∀ r ∈ base, r.Nodup ∧ ∀ j ∈ r, j < 15) ∧
    (base.map List.length).sum = 121 ∧ cap 3 base = true := by decide +kernel
def marks : Rows := [[6,7,9,10,12,13], [6,8,9,10,11,12], [7,8,9,10,11,13]]
theorem six625 : ((pick 6 base).filter (cap 2)) =
    marks.map (fun s => s.map (fun i => base[i]!)) := by decide +kernel
theorem seven625 : ((pick 7 base).filter (cap 2)) = [] := by decide +kernel
#print axioms order625
#print axioms sizes625
#print axioms listed625
#print axioms base625
#print axioms six625
#print axioms seven625
end A006625
