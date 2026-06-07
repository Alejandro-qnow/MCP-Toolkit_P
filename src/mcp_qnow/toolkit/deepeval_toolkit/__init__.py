from mcp_qnow.toolkit.utility_toolkit.json_response import err, ok


def run_answer_relevancy(input_text: str, output_text: str) -> str:
    try:
        from deepeval.metrics import AnswerRelevancyMetric
        from deepeval.test_case import LLMTestCase

        metric = AnswerRelevancyMetric(threshold=0.5)
        test_case = LLMTestCase(input=input_text, actual_output=output_text)
        metric.measure(test_case)
        return ok(
            {
                "metric": "answer_relevancy",
                "score": metric.score,
                "success": metric.is_successful(),
                "reason": metric.reason,
            }
        )
    except Exception as exc:
        return err(str(exc))


def run_geval(input_text: str, output_text: str, criteria: str) -> str:
    try:
        from deepeval.metrics import GEval
        from deepeval.test_case import LLMTestCase, LLMTestCaseParams

        metric = GEval(
            name="custom_geval",
            criteria=criteria,
            evaluation_params=[LLMTestCaseParams.INPUT, LLMTestCaseParams.ACTUAL_OUTPUT],
            threshold=0.5,
        )
        test_case = LLMTestCase(input=input_text, actual_output=output_text)
        metric.measure(test_case)
        return ok(
            {
                "metric": "geval",
                "score": metric.score,
                "success": metric.is_successful(),
                "reason": metric.reason,
            }
        )
    except Exception as exc:
        return err(str(exc))
