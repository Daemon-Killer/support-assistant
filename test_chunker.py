import pytest
from chunker import chunk_document, load_tokenizer, count_tokens, split_text_by_tokens
tok = load_tokenizer()
def test_all_chunks_fit_tokenizer_limit():
    doc = {"source_id":"s11",
            "version":1,
            "tenant":"acme_science",
            "sections":[{"heading_path":["Youngs doucle"],"text":"Youngs double slip expierment broke tradional physics"}]
    }
    r1 = chunk_document(doc,tok,"heading",256,0)
    r2 = chunk_document(doc,tok,"token_80",80,16)
    r3 = chunk_document(doc,tok,"token_160",160,32)
    for c in r3:
        assert c["token_count"]==count_tokens(tok,c["text"])<=160
    for c in r2:
        assert c["token_count"]==count_tokens(tok,c["text"])<=80
    for c in r1:
        assert c["token_count"]==count_tokens(tok,c["text"])<=256
def test_reproducible_chunk_ids():
    doc = {"source_id":"s11",
            "version":1,
            "tenant":"acme_science",
            "sections":[{"heading_path":["Youngs doucle"],"text":"Youngs double slip expierment broke tradional physics"}]
    }
    run1 = chunk_document(doc,tok,"heading",256,0)
    run2 = chunk_document(doc,tok,"heading",256,0)
    run3 = chunk_document(doc,tok,"heading",256,0)
    run4 = chunk_document(doc,tok,"heading",256,32)
    assert run1[0]["chunk_id"] == run2[0]["chunk_id"]
    assert run3[0]["chunk_id"]!=run4[0]["chunk_id"]

def test_reconstruct_passage_from_chunk_span():
    doc = {"source_id":"s11",
            "version":1,
            "tenant":"acme_science",
            "sections":[{"heading_path":["Youngs doucle"],"text":"Youngs double slip expierment broke tradional physics"}]
    }
    c = chunk_document(doc,tok,"heading",256,0)
    start,end = c[0]["char_span"]
    prefix = (" > ".join(c[0]["heading_path"])+"\n") if c[0]["heading_path"] else ""
    assert c[0]["text"].removeprefix(prefix) == doc["sections"][0]["text"][start:end]


def test_invalid_overlap_raises():
    with pytest.raises(ValueError):
        split_text_by_tokens(tok,"hello worldy","",80,80)
    with pytest.raises(ValueError):
        split_text_by_tokens(tok,":hello soif:","",90,-1)
def test_boundary_breaks_answer():
    # text = "NoSuchBeanDefinitionException" + ("filler "*45) + "Fix: annotate the repository class with @Repository"
    doc = {"source_id":"s11",
            "version":1,
            "tenant":"acme_science",
            "sections":[{"heading_path":["Youngs doucle"],"text":"Deployment failed on startup with NoSuchBeanDefinitionException for OrderRepository during Spring Boot application context initialization. During container boot, the service loads production YAML properties, configures the HikariCP PostgreSQL connection pool, registers Flyway database migrations, validates actuator health endpoints, initializes the Kafka consumer group, binds metrics to Micrometer Prometheus registries, and scans all service packages in order to wire controller and service dependencies before opening port 8080 for incoming HTTP traffic. Root cause and fix: OrderRepository is missing the @Repository annotation or sits outside the @SpringBootApplication @ComponentScan base package."}]
    }
    r1 = chunk_document(doc,tok,"heading",256,0)
    r2 = chunk_document(doc,tok,"token_80",80,16)
    r3 = chunk_document(doc,tok,"token_160",160,32)
    assert any("NoSuchBeanDefinitionException" in c["text"] and "@Repository" in c["text"] for c in r1)
    assert not any("NoSuchBeanDefinitionException" in c["text"] and "@Repository" in c["text"] for c in r2)
    assert  any("NoSuchBeanDefinitionException" in c["text"] and "@Repository" in c["text"] for c in r3)
    