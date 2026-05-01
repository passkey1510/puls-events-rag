"""Ragas automated evaluation pipeline for the RAG system."""

import json
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ragas import evaluate
from ragas.metrics._faithfulness import Faithfulness
from ragas.metrics._context_precision import LLMContextPrecisionWithoutReference
from ragas.dataset_schema import SingleTurnSample, EvaluationDataset
from ragas.llms import LangchainLLMWrapper
from ragas.embeddings import LangchainEmbeddingsWrapper
from langchain_mistralai import ChatMistralAI

from app.config import MISTRAL_API_KEY, MISTRAL_MODEL, TEST_SET_PATH
from app.rag.vectorstore import load_index
from app.rag.chain import build_rag_chain, ask
from app.rag.embeddings import get_embeddings


def load_test_set(max_questions: int = 0) -> list[dict]:
    with open(TEST_SET_PATH) as f:
        data = json.load(f)
    if max_questions > 0:
        data = data[:max_questions]
    return data


def run_evaluation(max_questions: int = 0):
    print("Loading index and building chain ...")
    vectorstore = load_index()
    chain, retriever = build_rag_chain(vectorstore)

    print("Loading test set ...")
    test_set = load_test_set(max_questions)
    print(f"  {len(test_set)} test questions loaded")

    print("Running RAG on test questions ...")
    samples = []
    for i, item in enumerate(test_set):
        question = item["question"]
        reference = item["reference_answer"]
        result = ask(chain, retriever, question)
        print(f"  [{i+1}/{len(test_set)}] {question[:60]}...")

        samples.append(
            SingleTurnSample(
                user_input=question,
                response=result["answer"],
                retrieved_contexts=result["contexts"],
            )
        )

    dataset = EvaluationDataset(samples=samples)

    print("\nEvaluating with Ragas ...")
    evaluator_llm = LangchainLLMWrapper(
        ChatMistralAI(model=MISTRAL_MODEL, api_key=MISTRAL_API_KEY)
    )
    evaluator_embeddings = LangchainEmbeddingsWrapper(get_embeddings())

    metrics = [
        Faithfulness(llm=evaluator_llm),
        LLMContextPrecisionWithoutReference(llm=evaluator_llm),
    ]

    results = evaluate(
        dataset=dataset,
        metrics=metrics,
        llm=evaluator_llm,
        embeddings=evaluator_embeddings,
    )

    print("\n" + "=" * 50)
    print("  EVALUATION RESULTS")
    print("=" * 50)

    results_df = results.to_pandas()
    output_path = Path(__file__).resolve().parent.parent / "data" / "evaluation_results.json"

    # Print per-metric averages
    for col in results_df.columns:
        if results_df[col].dtype in ("float64", "float32"):
            mean_val = results_df[col].dropna().mean()
            print(f"  {col}: {mean_val:.4f}")

    print("=" * 50)

    # Save detailed results
    results_df.to_json(output_path, orient="records", force_ascii=False, indent=2)
    print(f"\nDetailed results saved to {output_path}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("-n", "--max-questions", type=int, default=0,
                        help="Max questions to evaluate (0 = all)")
    args = parser.parse_args()
    run_evaluation(max_questions=args.max_questions)
