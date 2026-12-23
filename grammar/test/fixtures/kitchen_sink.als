module kitchen_sink

// A small directed graph, including cycles and isolated nodes.
sig Node { edge: set Node }

// Quotes can be part of an identifier; this is not a string literal.
sig s" in Node {}

pred connected[n: Node] { some n.edge }

fun neighbors[n: Node]: set Node {
  n.edge + edge.n
}

fun reachable[n: Node]: set Node {
  n.*edge
}

pred graphProperties {
  some Node
  all n: Node | n in reachable[n]
  no n: Node | n in n.^edge
  some disj a, b: Node | a -> b in edge
  #Node >= 2
}

/* Temporal operators are meaningful even with a static graph.
   The prime expression below refers to the next state's Node set. */
pred temporalProperties {
  always (Node' = Node)
  eventually some Node
  after (some Node implies once some Node)
}

assert ReachabilityIncludesSelf {
  all n: Node | n in n.*edge
}

assert NeighborsAreNodes {
  all n: Node | neighbors[n] in Node
}

// Named and anonymous commands exercise both command forms.
run connected
example: run graphProperties for 4
run temporalProperties for 3 but 1..4 steps
run { some n: Node | connected[n] } for 4
reachability: check ReachabilityIncludesSelf for 4
check NeighborsAreNodes for 4
check { all n: Node | n.edge in Node } for 4
