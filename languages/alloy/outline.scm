(module_declaration name: (_) @name) @item
(open_declaration name: (_) @name) @item
(signature_declaration name: (_) @name) @item
(enum_declaration name: (_) @name) @item
(fact_declaration name: (_) @name) @item
(assertion_declaration name: (_) @name) @item
(predicate_declaration name: (_) @name) @item
(function_declaration name: (_) @name) @item
(macro_declaration name: (_) @name) @item
(command label: (identifier) @name) @item
(command !label kind: _ @context name: (qualified_name) @name) @item
(command !label kind: _ @name target: (qualified_name)) @item
(command !label !name kind: _ @name target: (block)) @item
