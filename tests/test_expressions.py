from src.expressions import Variable, Lambda, Application

def test_variable_str():
    var = Variable("x")
    assert str(var) == "x"

def test_variable_eq():
    var1 = Variable("x")
    var2 = Variable("x")
    var3 = Variable("y")
    assert var1 == var2
    assert var1 != var3

def test_variable_hash():
    var1 = Variable("x")
    var2 = Variable("x")
    assert hash(var1) == hash(var2)

def test_lambda_str():
    lam = Lambda("x", Variable("x"))
    assert str(lam) == "(λx. x)"

def test_lambda_eq():
    lam1 = Lambda("x", Variable("x"))
    lam2 = Lambda("x", Variable("x"))
    lam3 = Lambda("y", Variable("y"))
    assert lam1 == lam2
    assert lam1 != lam3

def test_lambda_hash():
    lam1 = Lambda("x", Variable("x"))
    lam2 = Lambda("x", Variable("x"))
    assert hash(lam1) == hash(lam2)

def test_application_str():
    app = Application(Lambda("x", Variable("x")), Variable("y"))
    assert str(app) == "((λx. x) y)"

def test_application_eq():
    app1 = Application(Lambda("x", Variable("x")), Variable("y"))
    app2 = Application(Lambda("x", Variable("x")), Variable("y"))
    app3 = Application(Lambda("x", Variable("x")), Variable("z"))
    assert app1 == app2
    assert app1 != app3

def test_application_hash():
    app1 = Application(Lambda("x", Variable("x")), Variable("y"))
    app2 = Application(Lambda("x", Variable("x")), Variable("y"))
    assert hash(app1) == hash(app2)
