def evaluate_retreival(results, expected_chunk_id):
    retrieve_ids = [
        result["chunk_id"]
        for result in results
    ]
    return (
        expected_chunk_id
        in retrieve_ids
    )