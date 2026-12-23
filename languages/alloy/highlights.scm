(comment) @comment
(string) @string
(number) @number

[
  "module" "open" "as" "private" "abstract" "var" "sig" "extends"
  "enum" "fact" "assert" "pred" "fun" "let" "run" "check" "for"
  "but" "expect" "exactly" "disj" "all" "no" "some" "one" "lone"
  "set" "sum" "int" "seq" "else" "always" "eventually" "after"
  "before" "historically" "once" "until" "releases" "since" "triggered"
] @keyword

["univ" "none" "iden" "Int" "String" "steps" "this"] @constant.builtin

[
  "not" "!" "or" "||" "iff" "<=>" "implies" "=>" "and" "&&"
  "=" "in" "<" ">" "<=" "=<" ">=" "<<" ">>" ">>>" "+" "-"
  "++" "&" "->" "<:" ":>" "." "::" "~" "^" "*" "#" "'" "‘" "’"
] @operator

["(" ")" "[" "]" "{" "}"] @punctuation.bracket
["," ":" ";" "|" "/" "@"] @punctuation.delimiter

(module_declaration name: (qualified_name) @type)
(open_declaration name: (qualified_name) @type)
(open_declaration alias: (qualified_name) @type)
(signature_declaration name: (qualified_name) @type)
(enum_declaration name: (qualified_name) @type)
(enum_declaration member: (qualified_name) @constant)
(predicate_declaration name: (qualified_name) @function)
(function_declaration name: (qualified_name) @function)
(macro_declaration name: (qualified_name) @function)
(declaration name: (qualified_name) @variable)
(let_binding name: (identifier) @variable)
(command label: (identifier) @label)
