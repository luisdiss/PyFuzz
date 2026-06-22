from compiler.compiler import compiler as compile #update name to compile
from fuzzer.engines import EvolutionaryEngine
from fuzzer.oracles import grammar_oracle
from fuzzer.logger import Logger
from fuzzer.mutators import dumb_mutator


def arl_compiler(program:str) -> Exception | None:
    try: 
        compile(program)
        return None
    except Exception as e:
        return e

def main():
    sample_program = "func fol(a){return a+2*3}call fol(1)if 1 lt 2 gt 3{assign b=8}"
    logger = Logger("log.py")

    engine = EvolutionaryEngine(arl_compiler, grammar_oracle, dumb_mutator, sample_program, logger)
    engine.run()

if __name__ == "__main__":
    main()
