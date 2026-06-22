import random

def dumb_mutator(program: str):
        index = random.randint(0, len(program)-1)
        char = chr(random.randint(32, 126))
        return program[:index] + char + program[index+1:]