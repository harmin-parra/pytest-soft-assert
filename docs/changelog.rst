=========
Changelog
=========


2.0.0
=====

Bug fix
~~~~~~~

- assert_all method not working as expected.


1.0.2
=====

Change
------

- Supression of the stack trace for the soft_assert raised exception (``SoftAssertionError``).


1.0.1
=====

Improvement
------------

- ``raises`` and ``does_not_raise`` methods can receive a parameter containing a string or a regular expression that is tested against the exception string representation and its notes `[PEP 678] <https://peps.python.org/pep-0678/>`_.

  This improvement makes these two methods similar to the ``pytest.raises`` function.


1.0.0
=====

**Initial release**
