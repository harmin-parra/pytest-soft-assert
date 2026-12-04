=====
Usage
=====


Options
=======

These are the options that can be added to the ``pytest.ini`` file:

.. confval:: soft_assert_mode

   TYPE: ``str``

   DEFAULT VALUE: ``fail``

The soft assertion failure mode.

* ``fail``: Failed soft assertions will trigger a **failed** test status.
* ``xfail``: Failed soft assertions will trigger a **xfailed** test status.


API
===

The plugin provides the function scoped fixture ``soft_assert``.

.. code-block:: python

  def test_example(soft_assert)
      ...
      ...

The fixture provides the following methods:

Method-style verifications
--------------------------

soft_assert.verify
~~~~~~~~~~~~~~~~~~

``verify(condition: bool, msg: str = None)``

Verify a condition.

PARAMETERS:

* **condition**: The condition to verify.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.verify(x > 5)
  soft_assert.verify(x > 5, msg="Verify variable x")

soft_assert.equal
~~~~~~~~~~~~~~~~~

``equal(actual: object, expected: object, msg: str = None)``

Verify two values are equals.

PARAMETERS:

* **actual**: The first value to compare.
* **expected**: The second value to compare.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.equal(x, y)
  soft_assert.equal(x, y, msg="Verify x == y")

soft_assert.not_equal
~~~~~~~~~~~~~~~~~~~~~

``not_equal(actual: object, unexpected: object, msg: str = None)``

Verify two values are different.

PARAMETERS:

* **actual**: The first value to compare.
* **expected**: The second value to compare.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.not_equal(x, y)
  soft_assert.not_equal(x, y, msg="Verify x != y")

soft_assert.true
~~~~~~~~~~~~~~~~

``true(value: bool, msg: str = None)``

Verify a value is ``True``.

PARAMETERS:

* **value**: The value to verify.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.true(x)
  soft_assert.true(x, "Verify x is True")

soft_assert.false
~~~~~~~~~~~~~~~~~

``false(value: bool, msg: str = None)``

Verify a value is ``False``.

PARAMETERS:

* **value**: The value to verify.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.false(x)
  soft_assert.false(x, msg="Verify x is False")

soft_assert.none
~~~~~~~~~~~~~~~~

``none(value: object, msg: str = None)``

Verify a value is ``None``.

PARAMETERS:

* **value**: The value to verify.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.none(x)
  soft_assert.none(x, "Verify x is None")

soft_assert.not_none
~~~~~~~~~~~~~~~~~~~~

``not_none(value: object, msg: str = None)``

Verify a value is not ``None``.

PARAMETERS:

* **value**: The value to verify.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.not_none(x)
  soft_assert.not_none(x, msg="Verify x is not None")

soft_assert.instance_of
~~~~~~~~~~~~~~~~~~~~~~~

``instance_of(value: object, clazz: type, msg: str = None)``

Verify a value is an instance of class.

PARAMETERS:

* **value**: The value to verify.
* **clazz**: The expected class-type.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.instance_of(x, int)
  soft_assert.instance_of(x, int, msg="Verify x is of type int")

soft_assert.not_instance_of
~~~~~~~~~~~~~~~~~~~~~~~~~~~

``not_instance_of(value: object, clazz: type, msg: str = None)``

Verify a value is not an instance of class.

PARAMETERS:

* **value**: The value to verify.
* **clazz**: The unexpected class-type.
* **msg**: The message to display if the verification fails. (*optional*)

.. code-block:: python

  soft_assert.not_instance_of(x, str)
  soft_assert.not_instance_of(x, str, msg="Verify x is not of type str")

Context managers for exception verifications
--------------------------------------------

soft_assert.raises
~~~~~~~~~~~~~~~~~~

``raises(expected_exception: type[Exception] | tuple[type[Exception], ...] = None, match: str = None, msg: str = None) -> ExceptionInfo``

Verify that a code block raises an exception type or one of its subclasses.

PARAMETERS:

* **expected_exception**: The exception(s) to verify. (*optional*)
* **match**: The text or regular expression to verify in the exception string representation and its notes `(PEP 678) <https://peps.python.org/pep-0678/>`_. Cannot be ``""`` or ``r"^$"``. (*optional*)
* **msg**: The message to display if the verification fails. (*optional*)

**expected_exception** and **match** cannot be ``None`` simultaneously.

YIELDS: The information of the captured exception as an `ExceptionInfo <https://docs.pytest.org/en/stable/reference/reference.html#pytest.ExceptionInfo>`_ object.

.. code-block:: python

  with soft_assert.raises(ArithmeticError) as excinfo:
      5 / 0
  # Examine the raised exception (type, typename and value)
  print("The exception type: ", excinfo.type)
  print("The exception type name: ", excinfo.typename)
  print("The exception value: ", excinfo.value)
  print("The exception constructor arguments: ", excinfo.value.args)

  with soft_assert.raises(match="division by zero"):
      y / 0

  with soft_assert.raises(match=r"note \d+"):
      e = Exception("Exception message")
      e.add_note("note 1")
      e.add_note("note 2")
      raise e

soft_assert.does_not_raise
~~~~~~~~~~~~~~~~~~~~~~~~~~

``does_not_raise(unexpected_exception: type[Exception] | tuple[type[Exception], ...] = None, match: str = None, msg: str = None) -> ExceptionInfo``

Verify that a code block raises does not raise an exception type or one of its subclasses.

PARAMETERS:

* **unexpected_exception**: The exception(s) to verify. (*optional*)
* **match**: The text or regular expression to verify in the exception string representation and its notes `(PEP 678) <https://peps.python.org/pep-0678/>`_. Cannot be ``""`` or ``r"^$"``. (*optional*)
* **msg**: The message to display if the verification fails. (*optional*)

**unexpected_exception** and **match** cannot be ``None`` simultaneously.

YIELDS: The information of the captured exception as an `ExceptionInfo <https://docs.pytest.org/en/stable/reference/reference.html#pytest.ExceptionInfo>`_ object.

.. code-block:: python

  with soft_assert.does_not_raise(ArithmeticError):
      5 / 2

Other functions
---------------

soft_assert.assert_all
~~~~~~~~~~~~~~~~~~~~~~

``assert_all()``

Assert that all collected verifications are true.

Ends the test execution if any of the verifications fail.

Explicit calls to this method are not required, as it gets automatically called after the end of each test.

RAISES:

* ``pytest.fail.Exception``: If a verification fails and soft assertion mode is ``fail``.
* ``pytest.xfail.Exception``: If a verification fails and soft assertion mode is ``xfail``.

.. code-block:: python

  soft_assert.assert_all()

soft_assert.set_fail_mode
~~~~~~~~~~~~~~~~~~~~~~~~~

``set_fail_mode(fail_mode: Literal['fail', 'xfail'])``

Modify the soft assertion mode at runtime.

A soft assertion failure will result in the following test status:

* **failed** if the soft assertion mode is ``fail``.
* **xfailed** if the soft assertion mode is ``xfail``.

By default, the soft assertion mode is ``fail``.

PARAMETERS:

* **fail_mode**: The soft assertion mode. Accepted values: ``fail`` or ``xfail``.

.. code-block:: python

  soft_assert.set_fail_mode('xfail')
  verify(self, condition: bool, msg: str = None)
  """
  Verify a condition.
  Args:
      condition (bool): The condition to verify.
      msg (str): The message to display if the verification fails.
  """

  equal(self, actual: object, expected: object, msg: str = None)
  """
  Verify two values are equals.
  Args:
      actual (object): The first value to compare.
      expected (object): The second value to compare.
      msg (str): The message to display if the verification fails.
  """

  not_equal(self, actual: object, unexpected: object, msg: str = None)
  """
  Verify two values are different.
  Args:
      actual (object): The first value to compare.
      unexpected (object): The second value to compare.
      msg (str): The message to display if the verification fails.
  """

  true(self, condition: bool, msg: str = None)
  """
  Verify a condition is true.
  Args:
      condition (bool): The condition to verify.
      msg (str): The message to display if the verification fails.
  """

  false(self, condition: bool, msg: str = None)
  """
  Verify a condition is false.
  Args:
      condition (bool): The condition to verify.
      msg (str): The message to display if the verification fails.
  """

  none(self, obj: object, msg: str = None)
  """
  Verify a value is None.
  Args:
      obj (object): The value to verify.
      msg (str): The message to display if the verification fails.
  """

  not_none(self, obj: object, msg: str = None)
  """
  Verify a value is not None.
  Args:
      obj (object): The value to verify.
      msg (str): The message to display if the verification fails.
  """

  instance_of(self, obj: object, clazz: type, msg=None)
  """
  Verify a value is an instance of class.
  Args:
      obj (object): The value to verify.
      clazz (type):  The expected class-type.
      msg (str): The message to display if the verification fails.
  """

  not_instance_of(self, obj: object, clazz: type, msg: str = None)
  """
  Verify a value is not an instance of class.
  Args:
      obj (object): The value to verify.
      clazz (type):  The unexpected class-type.
      msg (str): The message to display if the verification fails.
  """

Raise context manager
---------------------

.. code-block:: python

  raises(self, expected_exception: Exception = Exception, msg: str = None)
  """
  Verify that a block raises a given exception.
  Args:
      expected_exception (Exception): The exception to verify.
      msg (str): The message to display if the verification fails.
  """

  does_not_raise(self, unexpected_exception: Exception = Exception, msg: str = None)
  """
  Verify that a block raises does not raise a given exception.
  Args:
      unexpected_exception (Exception): The exception to verify.
      msg (str): The message to display if the verification fails.
  """

~~~~

To assert all collected verifications before the end of the test:

.. code-block:: python

  assert_all()
  """ Verify that all supplied verifications are true. """

To modify the soft assertion mode at runtime:

.. code-block:: python

  set_fail_mode(fail_mode: Literal['fail', 'xfail'])
  """
  Set the soft assertion mode.
  A soft_assertion failure will result in the following test status:
    - Failed if the soft assertion mode is 'fail'.
    - XFailed if the soft assertion mode is 'xfail'.
  Args:
      fail_mode (str): The soft assertion mode. Possible values: 'fail' or 'xfail'.
  """


Examples
========


Method-style verifications:

.. code-block:: python

  def test_example_01(soft_assert):
      soft_assert.verify(5 > 0, "Verify a condition is true")
      soft_assert.true(x, "Verify variable x is true")
      soft_assert.equal(a, b, "Verify a and b are equal")
      soft_assert.not_none(y, "Verify variable y is not none")
      soft_assert.instance_of(5, int, "Verify a variable is instance of int")

Context manager for exception verifications:

.. code-block:: python

  def test_example_02(soft_assert):
      with soft_assert.raises(ArithmeticError) as excinfo:
          5 / 0
      # Examine the raised Exception (type and value)
      print("The exception type: ", excinfo.type)
      print("The exception value: ", excinfo.value)

To assert all collected verifications before the end of the test:

.. code-block:: python

  def test_example_03(soft_assert):
      soft_assert.verify(5 < 0)
      soft_assert.none(None)
      # Assert verifications and stop test execution if a verification fails.
      soft_assert.assert_all()
      # Continue the test with other soft assertions
      soft_assert.false(False)
      soft_assert.verify(5 == 0)
      soft_assert.assert_all()


To modify the soft assertion mode for one particular test:

.. code-block:: python

  def test_example_04(soft_assert):
      soft_assert.set_fail_mode('xfail')
      soft_assert.verify(5 > 0)
      soft_assert.true(x)


Warning
=======

This plugin modifies the status of test results.

If other Pytest plugins need to read test result status, those plugins need to explicitly call **pytest_soft_assert** plugin to get the updated test result status.

This is a code snippet that other plugins can include:

.. code-block:: python

  @pytest.hookimpl(hookwrapper=True)
  def pytest_runtest_makereport(item, call):
      outcome = yield
      report = outcome.get_result()

    if (
        call.when == "call" and
        "soft_assert" in item.fixturenames and
        item.config.pluginmanager.has_plugin("pytest_soft_assert")
    ):
        pytest_soft_assert = item.config.pluginmanager.get_plugin("pytest_soft_assert")
        report = pytest_soft_assert.update_test_status(report, item, call)
