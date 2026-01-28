from semantico.ast import *

class TACGenerator:
    def __init__(self):
        self.code = []
        self.temp_count = 0
        self.label_count = 0


    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def emit(self, op, a=None, b=None, c=None):
        self.code.append((op, a, b, c))

    def visit(self, node):
        method = f"visit_{node.__class__.__name__}"
        return getattr(self, method)(node)
    def visit_IntLiteral(self, node):
        t = self.new_temp()
        self.emit("ASSIGN", node.value, None, t)
        return t

    def visit_FloatLiteral(self, node):
        t = self.new_temp()
        self.emit("ASSIGN", node.value, None, t)
        return t
    def visit_Var(self, node):
        return node.name
    def visit_BinOp(self, node):
        left = self.visit(node.left)
        right = self.visit(node.right)
        t = self.new_temp()

        op_map = {
            '+': 'ADD', '-': 'SUB',
            '*': 'MUL', '/': 'DIV',
            ']': 'GT', '<': 'LT',
            '==': 'EQ', '!=': 'NE'  ,'X': 'AND'
        }

        self.emit(op_map[node.op], left, right, t)
        return t
    def visit_UnaryOp(self, node):
        expr = self.visit(node.expr)
        t = self.new_temp()
        self.emit("NOT", expr, None, t)
        return t
    def visit_VarDecl(self, node):
        if node.init_expr:
            value = self.visit(node.init_expr)
            self.emit("ASSIGN", value, None, node.name)
    def visit_Assignment(self, node):
        value = self.visit(node.expr)
        self.emit("ASSIGN", value, None, node.name)
    def visit_Output(self, node):
        for param in node.params:
            if param is None:
                continue

            if isinstance(param, str):
                self.emit("PRINT_STR", param, None, None)
            else:
                val = self.visit(param)
                self.emit("PRINT", val, None, None)
    def visit_Input(self, node):
        self.emit("READ", None, None, node.name)
    def visit_Program(self, node):
        for instr in node.instructions:
            self.visit(instr)
    def visit_Block(self, node):
        for instr in node.instructions:
            self.visit(instr)
    def visit_Num(self, node):
        t = self.new_temp()
        self.emit("ASSIGN", node.value, None, t)
        return t
    def visit_Bool(self, node):
        t = self.new_temp()
        self.emit("ASSIGN", node.value, None, t)
        return t
    def visit_If(self, node):
        cond = self.visit(node.condition)
        else_label = self.new_label()
        end_label = self.new_label()

        self.emit("IF_FALSE", cond, None, else_label)

        for instr in node.then_block.instructions:
            self.visit(instr)

        self.emit("GOTO", None, None, end_label)
        self.emit("LABEL", None, None, else_label)

        if node.else_block:
            for instr in node.else_block.instructions:
                self.visit(instr)

        self.emit("LABEL", None, None, end_label)
    def visit_While(self, node):
        start = self.new_label()
        end = self.new_label()

        self.emit("LABEL", None, None, start)

        cond = self.visit(node.condition)
        self.emit("IF_FALSE", cond, None, end)

        for instr in node.block.instructions:
            self.visit(instr)

        self.emit("GOTO", None, None, start)
        self.emit("LABEL", None, None, end)