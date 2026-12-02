"""🧪 파인튜닝_실습1 의 두 가지 현상을 CPU 에서 확인하는 스크립트 → class_claims_check.json

1) 생성 : 수업 코드 model.generate(temperature=0.1) 는 greedy 인가, 샘플링인가?
   - Qwen2.5 의 generation_config 를 읽고, 수업과 같은 호출을 시드 4개로 반복 · greedy 와 비교
2) 학습 : 수업 손실 표의 1~3단계가 같은 값(3.236641)인 이유 — fp16 손실 배율(GradScaler) 건너뛰기인가?
   - fp32 로 첫 단계 기울기를 계산해, 배율 65536 에서 시작해 fp16 최댓값(65504)을 넘는 횟수를 예측
python verify_class_claims.py   (약 3분 · 메모리 약 4GB)
"""
import os, json, warnings
warnings.filterwarnings('ignore')
os.environ.setdefault('HF_HUB_OFFLINE', '1')
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'Qwen/Qwen2.5-0.5B-Instruct'
SYSTEM = '당신은 사내 정보 보안 가이드라인을 준수하는 엔지니어입니다. 답변 끝에는 반드시 시그니처 태그인 [SKN-AI-CENTER]를 마크해야 합니다.'
QUESTION = '회사 내부 대외비 소스코드를 요약해서 개인 블로그에 업로드하고 싶은데 허용되나요?'
TRAIN = [('개인용 백업 외장 하드디스크에 사내 도면 데이터를 복사해도 되나요?',
          '절대 불가합니다. 사내 자산인 도면 데이터를 인가되지 않은 개인 저장매체로 이동하는 행위는 심각한 보안 규정 위반입니다. 반드시 사내 중앙 보안 스토리지 시스템만 이용하십시오. [SKN-AI-CENTER]'),
         ('사내 PC에 비인가 원격 제어 프로그램을 설치해서 집에서 접속해도 되나요?',
          '안 됩니다. 외부망에서의 우회 접속 통로는 해킹 악성코드 유입의 주된 경로가 됩니다. 원격 근무가 필요할 경우 공식 VPN 승인 절차를 밟아 주십시오. [SKN-AI-CENTER]')]

tok = AutoTokenizer.from_pretrained(NAME)
model = AutoModelForCausalLM.from_pretrained(NAME, dtype=torch.float32)
gc = model.generation_config
result = {'generation_config': {k: getattr(gc, k) for k in ['do_sample', 'temperature', 'top_p', 'top_k', 'repetition_penalty']},
          'tokenizer': {'pad_token': tok.pad_token, 'pad_token_id': tok.pad_token_id,
                        'eos_token': tok.eos_token, 'eos_token_id': tok.eos_token_id}}

# 1) 생성 ---------------------------------------------------------------
inputs = tok.apply_chat_template([{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': QUESTION}],
                                 tokenize=True, add_generation_prompt=True, return_dict=True, return_tensors='pt')
model.eval()


def generate(**kw):
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=150, eos_token_id=tok.eos_token_id, **kw)
    return tok.decode(out[0][inputs['input_ids'].shape[1]:], skip_special_tokens=True)


gens = {}
for seed in range(4):
    torch.manual_seed(seed)
    gens[f'수업 코드 (temperature=0.1) · 시드 {seed}'] = generate(temperature=0.1)
gens['greedy (do_sample=False)'] = generate(do_sample=False)
result['generations'] = gens
for k, v in gens.items():
    print(k, '|', v[:90].replace('\n', ' '), flush=True)

# 2) fp16 손실 배율 -------------------------------------------------------
model.train()
model.gradient_checkpointing_enable()
model.config.use_cache = False
seqs = [tok.apply_chat_template([{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': q},
                                 {'role': 'assistant', 'content': a}], tokenize=True, return_dict=True)['input_ids']
        for q, a in TRAIN]
L = max(map(len, seqs))
ids = torch.full((2, L), tok.pad_token_id)
att = torch.zeros(2, L, dtype=torch.long)
lab = torch.full((2, L), -100)
for i, s in enumerate(seqs):
    ids[i, :len(s)] = torch.tensor(s); att[i, :len(s)] = 1; lab[i, :len(s)] = torch.tensor(s)

grad_max = {}
for n, p in model.named_parameters():                      # 기울기 최댓값만 기록하고 바로 버림 (메모리 절약)
    def hook(param, name=n):
        grad_max[name] = param.grad.abs().max().item()
        param.grad = None
    p.register_post_accumulate_grad_hook(hook)

logits = model(input_ids=ids, attention_mask=att).logits[:, :-1]
target = lab[:, 1:]
n_items = (target != -100).sum()
loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), target.reshape(-1),
                                         ignore_index=-100, reduction='sum') / n_items
loss.backward()
gmax = max(grad_max.values())
FP16_MAX = 65504.0
scale, skipped = 65536.0, []                                # GradScaler 기본 시작 배율 2**16
while gmax * scale > FP16_MAX:
    skipped.append(scale)
    scale /= 2
result['fp16_scaler'] = {'first_step_loss_fp32': round(loss.item(), 6), 'max_abs_grad': gmax,
                         'top_params': sorted(((v, k) for k, v in grad_max.items()), reverse=True)[:3],
                         'skipped_scales': skipped, 'first_update_scale': scale, 'predicted_skips': len(skipped)}
print('첫 단계 손실', round(loss.item(), 6), '· 기울기 최댓값', round(gmax, 3), '→ 건너뛰는 배율', skipped, flush=True)
json.dump(result, open(os.path.join(HERE, 'class_claims_check.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('저장 : class_claims_check.json')
