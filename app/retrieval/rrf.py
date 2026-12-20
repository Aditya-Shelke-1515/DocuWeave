from collections import defaultdict
def reciprocal_rank_fusion(result_lists: list[list[dict]], k: int=60) -> list[dict]:
    scores=defaultdict(float); records={}
    for results in result_lists:
        for rank, item in enumerate(results, start=1):
            scores[item["id"]]+=1.0/(k+rank); records[item["id"]]=item
    return [{**records[key],"rrf_score":scores[key]} for key in sorted(scores,key=scores.get,reverse=True)]
