// ABI bridge for the exact llama.cpp build, using function pointers from the local shared library.
#include "llama.h"
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API __attribute__((visibility("default")))
#endif
API struct llama_model * open_q(
    struct llama_model_params (*defaults)(void),
    struct llama_model *(*loader)(const char *,struct llama_model_params),
    const char *name, int gpu) {
    struct llama_model_params p=defaults();
    p.n_gpu_layers=gpu;
    // Retain the standard loader policy.
    return loader(name,p);
}
static float features[128*2048];
static int used = 0;
static void (*copy_tensor)(const struct ggml_tensor *,void *,size_t,size_t);
static bool capture(struct ggml_tensor *t,bool ask,void *user) {
    const char *p="result_norm"; int i=0;
    while (p[i] && t->name[i]==p[i]) i++;
    if(p[i] || t->name[i]) return !ask;
    if(ask) return true;
    if(t->ne[0]!=2048 || t->ne[1]>128 || t->type!=GGML_TYPE_F32 || t->nb[1]!=2048*sizeof(float)){used=-1;return true;}
    used=(int)t->ne[1];
    copy_tensor(t,features,0,used*2048*sizeof(float));
    return true;
}
API float * get_rows(int n) {return n==used ? features : (float *)0;}
API int got(void){return used;}
API struct llama_context * make_context(
    struct llama_context_params (*defaults)(void),
    struct llama_context * (*build)(struct llama_model*,struct llama_context_params),
    struct llama_model *m, int threads,void (*reader)(const struct ggml_tensor *,void *,size_t,size_t)) {
    struct llama_context_params c=defaults();
    c.n_ctx=4096; c.n_batch=128; c.n_ubatch=128;
    c.n_threads=threads; c.n_threads_batch=threads;
    c.n_seq_max=2; c.kv_unified=true; c.embeddings=false;
    c.cb_eval=capture; copy_tensor=reader;
    c.pooling_type=LLAMA_POOLING_TYPE_NONE;
    return build(m,c);
}
API int run_block(int (*decode)(struct llama_context*,struct llama_batch),
                  struct llama_context *ctx,llama_token*ids,int n,int start,int seq,int output) {
    used=0;
    if(n>128 || n<1) return -20;
    llama_pos positions[128]; int32_t nseq[128]; llama_seq_id *seqids[128];
    int8_t mask[128];
    struct llama_batch b={0};
    for(int i=0;i<n;i++){ positions[i]=start+i; nseq[i]=1; seqids[i]=&seq; mask[i]=(i>=n-output); }
    b.n_tokens=n; b.token=ids; b.pos=positions; b.n_seq_id=nseq; b.seq_id=seqids; b.logits=mask;
    return decode(ctx,b);
}
