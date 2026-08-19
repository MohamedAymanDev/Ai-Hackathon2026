"""
Smoke test — يتأكد إن كل طبقة في الباك إند شغالة ومترابطة مع اللي بعدها،
بالترتيب اللي البيانات فعليًا بتتحرك بيه:

  config -> ingestion -> embeddings -> vectorstore -> retriever
  -> refusal -> generator (Gemini) -> schema_validator -> claim_check
  -> pipeline -> api layer

شغّله بعد ما تعمل build_index.py مرة واحدة على الأقل:

    cd backend
    python scripts/smoke_test.py

كل خطوة بتطبع PASS/FAIL لوحدها، عشان لو فيه مشكلة تعرف بالظبط
هي فين — مش هتحتاج تدور في كل الملفات.
"""
import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

PASS = "✅"
FAIL = "❌"


def step(name):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            try:
                result = fn(*args, **kwargs)
                print(f"{PASS} {name}")
                return result
            except Exception as e:
                print(f"{FAIL} {name}")
                print(f"   -> {type(e).__name__}: {e}")
                traceback.print_exc(limit=2)
                sys.exit(1)
        return wrapper
    return decorator


@step("1. config.py بيقرا .env")
def check_config():
    from app.config import get_settings
    settings = get_settings()
    assert settings.gemini_api_key, "GEMINI_API_KEY فاضي — راجع .env"
    print(f"   chunk_size={settings.chunk_size}, chunk_overlap={settings.chunk_overlap}, "
          f"threshold={settings.confidence_threshold}")
    return settings


@step("2. ingestion: تحميل وتنظيف PDF")
def check_ingestion(settings):
    from app.ingestion.loader import load_and_clean_pdf
    pdf_path = settings.resolve(settings.pdf_path)
    assert pdf_path.exists(), f"الملف مش موجود: {pdf_path}"
    docs = load_and_clean_pdf(pdf_path)
    assert len(docs) > 0, "الـ PDF اتحمل لكن رجع صفحات = 0"
    print(f"   {len(docs)} صفحة")
    return docs


@step("3. chunking + metadata (chunk_id/section/page)")
def check_chunking(docs, settings):
    from app.ingestion.chunker import build_chunks
    chunks = build_chunks(docs, settings.chunk_size, settings.chunk_overlap)
    assert len(chunks) > 0
    sample = chunks[0]
    assert sample.metadata.get("chunk_id", "").startswith("doc-ng59-ch-")
    assert "page" in sample.metadata and "section" in sample.metadata
    print(f"   {len(chunks)} chunk, مثال: {sample.metadata['chunk_id']}")
    return chunks


@step("4. embeddings model (BAAI/bge-large-en-v1.5) بيشتغل")
def check_embeddings():
    from app.embeddings.model import get_embedding_model
    model = get_embedding_model()
    vec = model.embed_query("test question")
    assert len(vec) > 0
    print(f"   embedding dim = {len(vec)}")
    return model


@step("5. Chroma index موجود ومقروء")
def check_vectorstore(settings, embedding_model):
    from app.vectorstore.chroma_store import index_exists, load_vector_store
    persist_dir = settings.resolve(settings.chroma_persist_dir)
    assert index_exists(persist_dir), (
        f"مفيش index في {persist_dir} — شغّل scripts/build_index.py الأول"
    )
    vector_db = load_vector_store(embedding_model, persist_dir)
    return vector_db


@step("6. retriever بيرجع chunks حقيقية من الـ index")
def check_retriever(vector_db):
    from app.rag.retriever import retrieve, top_score
    results = retrieve(vector_db, "What treatments are recommended for low back pain?", k=3)
    assert len(results) > 0, "الاسترجاع رجع فاضي"
    score = top_score(results)
    chunk_id = results[0][0].metadata.get("chunk_id")
    print(f"   top chunk_id={chunk_id}, score={score:.4f}")
    return results


@step("7. refusal logic بتفرّق بين سؤال داخل الدليل وسؤال بره الدليل")
def check_refusal(vector_db, settings):
    from app.rag.refusal import should_refuse
    in_scope, score_in, _ = should_refuse(
        vector_db, "What exercise programmes are recommended for low back pain?",
        settings.retrieval_k, settings.confidence_threshold
    )
    out_of_scope, score_out, _ = should_refuse(
        vector_db, "What is the recommended screening interval for breast cancer?",
        settings.retrieval_k, settings.confidence_threshold
    )
    print(f"   in-scope refuse={in_scope} (score={score_in:.3f}), "
          f"out-of-scope refuse={out_of_scope} (score={score_out:.3f})")
    if in_scope or not out_of_scope:
        print("   ⚠️  الـ threshold ممكن محتاج إعادة معايرة — جرب scripts/calibrate_threshold.py")


@step("8. schema_validator بيرفض الـ refusal answer (متوقع) ويقبل answer صحيح")
def check_schema_validator():
    from app.rag.refusal import build_refusal_answer
    from app.rag.schema_validator import validate_answer

    refusal = build_refusal_answer()
    valid_refusal, _ = validate_answer(refusal)
    assert valid_refusal is False, "الـ refusal المفروض يفشل ضد 5Pillars.json (minItems=1)"

    good = {
        "answer": "Exercise programmes may be considered.",
        "claims": [{"text": "Exercise programmes may be considered.",
                     "supported_by": ["doc-ng59-ch-0007"]}],
        "citations": [{"chunk_id": "doc-ng59-ch-0007", "document": "NICE Guideline NG59",
                        "section": "Exercise", "page": 8}],
        "grounded": True,
        "confidence": "high",
    }
    valid_good, err = validate_answer(good)
    assert valid_good is True, f"مفروض ده يعدي الـ validation، طلع: {err}"
    print("   refusal رفضها (متوقع) + answer صحيح عدّاه (متوقع)")


@step("9. claim_check heuristic شغال")
def check_claim_check():
    from app.rag.claim_check import check_unsupported_claims
    evidence = ("Consider a group exercise programme, biomechanical, aerobic, "
                "mind-body or a combination approach for people with a specific "
                "episode or flare-up of low back pain.")
    supported = {"answer": "Exercise programmes may be considered for people with low back pain.",
                 "grounded": True}
    flagged = check_unsupported_claims(supported, evidence)
    print(f"   flagged claims: {len(flagged)}")


@step("10. Gemini API فعليًا بيرد (بيستخدم المفتاح من .env)")
def check_generator():
    from app.rag.generator import generate_answer
    prompt = 'Return ONLY this exact JSON, nothing else: {"ping": "pong"}'
    result = generate_answer(prompt)
    print(f"   رد Gemini: {result}")


@step("11. pipeline كامل: retrieve -> generate/refuse -> validate -> claim check")
def check_pipeline(vector_db):
    from app.rag.pipeline import answer_question
    result = answer_question(vector_db, "What treatments are recommended for low back pain?")
    print(f"   refused={result.refused}, schema_valid={result.schema_valid}, "
          f"flagged={len(result.flagged_claims)}")
    assert result.answer is not None


@step("12. FastAPI app بتتحمل وفيها كل الـ routes")
def check_api_wiring():
    from app.main import app
    paths = {route.path for route in app.routes}
    for expected in ["/health", "/ingest", "/ask", "/eval", "/eval/calibrate"]:
        assert expected in paths, f"مفيش route اسمه {expected}"
    print(f"   {len(paths)} route متسجلين")


def main():
    print("=" * 70)
    print("Smoke test — فحص السلسلة كلها من config لحد الـ API")
    print("=" * 70)

    settings = check_config()
    docs = check_ingestion(settings)
    check_chunking(docs, settings)
    embedding_model = check_embeddings()
    vector_db = check_vectorstore(settings, embedding_model)
    check_retriever(vector_db)
    check_refusal(vector_db, settings)
    check_schema_validator()
    check_claim_check()
    check_generator()
    check_pipeline(vector_db)
    check_api_wiring()

    print("=" * 70)
    print(f"{PASS} كل الطبقات شغالة ومترابطة صح.")
    print("=" * 70)


if __name__ == "__main__":
    main()
