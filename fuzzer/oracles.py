from compiler.lark_parser import parser


def grammar_oracle(program: str) -> bool:
    try:
        parser.parse(program)
        return True
    except Exception:
        return False