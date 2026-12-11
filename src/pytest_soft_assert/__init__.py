import pytest
from .exception import SoftAssertionError
from .soft_assert import SoftAssert


def update_test_status(
    report: pytest.TestReport,
    item: pytest.Item,
    call: pytest.CallInfo,
    external_call: bool = True
) -> pytest.TestReport:
    """
    Modify the test result status according to the soft assertion verifications.
    """
    if call.when != "call" or "soft_assert" not in item.funcargs:
        return report
    # Get the 'soft_assert' fixture if it was declared in test signature
    if "soft_assert" in item.fixturenames:
        fx_soft_assert: SoftAssert = item.funcargs["soft_assert"]
    else:
        return report

    # if external_call:
    #     _debug_msg(report, "pytest_soft_assert was called by another plugin\n")

    if len(getattr(fx_soft_assert._exc, "__notes__", [])) > 0:
        excinfo = pytest.ExceptionInfo.from_exc_info((type(fx_soft_assert._exc), fx_soft_assert._exc, None))
        setattr(report, "softexcinfo", excinfo)
    if len(getattr(fx_soft_assert._exc, "__notes__", [])) == 0:
        # _debug_msg(report, "Nothing to do. Soft assertion passed or failed during test execution\n")
        # _debug_append_section(report)
        return report

    # _debug_phase(report, item, call, "before")

    is_fail_mode = fx_soft_assert._fail_mode == "fail"
    has_wasxfail = getattr(report, "wasxfail", None) is not None
    has_xfail_marker = item.get_closest_marker("xfail") is not None

    exc = pytest.fail.Exception(pytrace=True) if is_fail_mode else pytest.xfail.Exception(pytrace=False)
    excinfo = pytest.ExceptionInfo.from_exc_info((type(exc), exc, None))
    # excinfo = build_exc_info(exc)

    if report.outcome == "passed":
        if has_wasxfail:
            report.outcome = "skipped"
        else:
            if is_fail_mode:
                report.outcome = "failed"
            else:
                report.outcome = "skipped"
                report.wasxfail = ""
                call.excinfo = excinfo

    if report.outcome == "skipped":
        if not call.excinfo:
            call.excinfo = excinfo

        if is_fail_mode:
            if has_wasxfail:
                if not has_xfail_marker:
                    report.outcome = "failed"
                    delattr(report, "wasxfail")
            else:
                if has_xfail_marker:
                    report.outcome = "skipped"
                    report.wasxfail = ""
                else:
                    report.outcome = "failed"
        else:
            if not has_wasxfail:
                report.wasxfail = ""

    # _debug_phase(report, item, call, "after")
    # _debug_append_section(report)
    return report


'''
DEBUG = True


def _debug_msg(
    report: pytest.TestReport,
    msg: str
) -> None:
    if not DEBUG:
        return
    current_msg = getattr(report, "soft_assert_debug_msg", None)
    msg = msg if current_msg is None else current_msg + '\n' + msg
    setattr(report, "soft_assert_debug_msg", msg)


def _debug_phase(
    report: pytest.TestReport,
    item: pytest.Item,
    call: pytest.CallInfo,
    phase: str
) -> None:
    if not DEBUG:
        return
    debug = []
    indent = 4 * ' '
    if call.when == "call":
        debug.append(f"{indent}outcome: {report.outcome}")
        if hasattr(report, "wasxfail"):
            debug.append(f"{indent}wasxfail: {report.wasxfail}")
        if hasattr(call.excinfo, "value") and hasattr(call.excinfo, "typename"):
            debug.append(f"{indent}exc.type: {call.excinfo.typename}")
            debug.append(f"{indent}exc.value: {call.excinfo.value}")
            if hasattr(call.excinfo.value, "output"):
                debug.append(f"{indent}exc.msg: {call.excinfo.value.msg}")
        if item.get_closest_marker("xfail"):
            debug.append(f"{indent}mark.xfail: {item.get_closest_marker('xfail')}")
    if len(debug) > 0:
        setattr(report, f"soft_assert_debug_msg_{phase}", '\n'.join(debug))


def _debug_append_section(report: pytest.TestReport) -> None:
    if not DEBUG:
        return
    output = []
    if hasattr(report, "soft_assert_debug_msg"):
        output.append(report.soft_assert_debug_msg)
        delattr(report, "soft_assert_debug_msg")
    if hasattr(report, "soft_assert_debug_msg_before"):
        output.append(f"Before result update\n{report.soft_assert_debug_msg_before}")
        delattr(report, "soft_assert_debug_msg_before")
    if hasattr(report, "soft_assert_debug_msg_after"):
        output.append(f"After result update\n{report.soft_assert_debug_msg_after}")
        delattr(report, "soft_assert_debug_msg_after")
    if len(output) > 0:
        report.sections.append(("Soft Assert Debug", '\n\n'.join(output)))
'''


__all__ = ['update_test_status', 'SoftAssertionError']
