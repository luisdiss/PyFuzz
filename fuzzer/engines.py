import random
import sys
from abc import abstractmethod
from time import time
from typing import Callable
from compiler.errors import CompilationError
from fuzzer.logger import Logger


class Engine():
    def __init__(self, compiler: Callable, oracle: Callable[[str], bool], mutator: Callable[[str], str], program: str, logger: Logger):
        self.compiler = compiler
        self.oracle = oracle
        self.mutator = mutator
        self.program = program
        self.logger = logger
        self.coverage = set()
    
    @abstractmethod
    def run(self):
        pass

    def traced(self, fn, *args) -> tuple[set, Exception]:
        covered = set()
        def tracer(frame, event, arg) -> Callable:
            if event == "line":
                covered.add((frame.f_code.co_filename, frame.f_lineno))
            return tracer

        sys.settrace(tracer)
        try:
            error = fn(*args)
        finally:
            sys.settrace(None)
        return covered, error

    def fuzz(self, program: str) -> tuple[float, set]:
        valid = self.oracle(program)
        
        start = time()
        covered, error = self.traced(self.compiler, program)
        elapsed = time() - start
        
        if error is None and not valid:
            self.logger.log(program, "invalid program compiled successfully")
        elif isinstance(error, CompilationError) and valid:
            self.logger.log(program, error)
        elif error and not isinstance(error, CompilationError):
            self.logger.log(program, error)

        return elapsed, covered
            

class EvolutionaryEngine(Engine):
    def __init__(self, compiler, oracle, mutator, program, logger):
        super().__init__(compiler, oracle, mutator, program, logger)
        self.corpus: list[str] = []
        self.weights: list[float] = []
    
    def run(self, iterations = 10_000) -> None:
        for _ in range(iterations):
            program = self.select()

            mutated_program = self.mutator(program)
            metrics = self.fuzz(mutated_program)

            self.update_corpus(mutated_program, metrics)

    def update_corpus(self, mutated_program, metrics) -> None:
        elapsed, covered = metrics

        novel = covered - self.coverage
        if novel:
            self.coverage |= covered
            weight = self.weight(elapsed, len(novel))
            self.corpus.append(mutated_program)
            self.weights.append(weight)

    def select(self) -> str:
        program = random.choices(self.corpus,  self.weights)[0] if self.corpus else self.program
        return  program
    
    def weight(self, elapsed: float, novelties: int) -> float:
        return novelties / (elapsed + 1e-9)
