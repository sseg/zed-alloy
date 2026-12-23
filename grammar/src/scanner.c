#include "tree_sitter/parser.h"
#include <stdbool.h>
#include <stddef.h>
#include <wctype.h>

void *tree_sitter_alloy_external_scanner_create(void) { return NULL; }
void tree_sitter_alloy_external_scanner_destroy(void *payload) { (void)payload; }
unsigned tree_sitter_alloy_external_scanner_serialize(void *payload, char *buffer) { (void)payload; (void)buffer; return 0; }
void tree_sitter_alloy_external_scanner_deserialize(void *payload, const char *buffer, unsigned length) { (void)payload; (void)buffer; (void)length; }

static bool consume(TSLexer *lexer, const char *text) {
  while (*text) {
    if (lexer->lookahead != *text++) return false;
    lexer->advance(lexer, false);
  }
  return true;
}

bool tree_sitter_alloy_external_scanner_scan(void *payload, TSLexer *lexer, const bool *valid_symbols) {
  (void)payload;
  if (!valid_symbols[0]) return false;
  while (iswspace(lexer->lookahead)) lexer->advance(lexer, true);
  switch (lexer->lookahead) {
    case 's': if (!consume(lexer, "s")) return false; if (lexer->lookahead == 'e') { if (!consume(lexer, "et")) return false; } else if (!consume(lexer, "ome")) return false; break;
    case 'o': if (!consume(lexer, "one")) return false; break;
    case 'l': if (!consume(lexer, "lone")) return false; break;
    default: return false;
  }
  lexer->mark_end(lexer);
  for (;;) {
    while (iswspace(lexer->lookahead)) lexer->advance(lexer, false);
    if (lexer->lookahead == '/') {
      lexer->advance(lexer, false);
      if (lexer->lookahead == '/') {
        while (lexer->lookahead && lexer->lookahead != '\n' && lexer->lookahead != '\r') lexer->advance(lexer, false);
      } else if (lexer->lookahead == '*') {
        lexer->advance(lexer, false);
        bool star = false, closed = false;
        while (lexer->lookahead) {
          if (star && lexer->lookahead == '/') { lexer->advance(lexer, false); closed = true; break; }
          star = lexer->lookahead == '*';
          lexer->advance(lexer, false);
        }
        if (!closed) return false;
      } else return false;
    } else if (lexer->lookahead == '-') {
      lexer->advance(lexer, false);
      if (lexer->lookahead == '>') { lexer->result_symbol = 0; return true; }
      if (lexer->lookahead != '-') return false;
      while (lexer->lookahead && lexer->lookahead != '\n' && lexer->lookahead != '\r') lexer->advance(lexer, false);
    } else return false;
  }
}
