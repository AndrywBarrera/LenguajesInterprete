import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.dataConfigure.pipeline import run_mathlite
from app.lexer.lexer import Lexer
from app.parser.parser import Parser
from app.semantic import SemanticAnalyzer
from app.interpreter.interpreter import Interpreter