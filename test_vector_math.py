import pytest
from vector_math import length
from vector_math import cosine
from vector_math import dot

def test_dot_product():
    assert dot((1,0),(1,1))==1
    assert dot((1,0),(0,2))==0

def test_length_and_cosine_floats():
    assert length((1,1)) == pytest.approx(2**0.5)
    assert length((1,0))==1
    assert length((0,2)) == 2
    assert cosine((1,0),(1,1)) == pytest.approx(1/(2**0.5))
    assert cosine((1,0),(0,2)) == 0
    assert cosine((0,2),(2,2)) == pytest.approx(2/((2**0.5)*2))
    

def test_invalid_inputs():
    with pytest.raises(ValueError):
        dot((1,2,4),())
    with pytest.raises(ValueError):
        cosine((9,0),(0,0))

def test_check_double():
    assert length((2,2)) == pytest.approx(2*(2**0.5))
    assert cosine((2,0),(2,2))==pytest.approx(1/(2**0.5))