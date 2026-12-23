(
  (source_file
    (command
      label: (identifier) @command_name) @run)
  (#set! tag alloy-named-command)
)

(
  (source_file
    (command
      !label
      name: (qualified_name) @command_name
      target: (block)) @run)
  (#set! tag alloy-named-command)
)

(
  (source_file
    (command
      !label
      target: (qualified_name) @command_name) @run)
  (#set! tag alloy-named-command)
)

(
  (source_file
    (command
      !label
      !name
      target: (block)) @run)
  (#set! tag alloy-anonymous-command)
)
