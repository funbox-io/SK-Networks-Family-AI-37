"""🧪 파인튜닝_실습1 을 GPU 없이(CPU · 메모리 8GB) 재현하는 스크립트.

python finetune_cpu_repro.py full   → 전체 파인튜닝 (수업과 같은 데이터 · 에폭 · 학습률 · 배치)
python finetune_cpu_repro.py lora   → 같은 데이터로 LoRA (r=8) 비교
python finetune_cpu_repro.py full_completion → full 과 같지만 '답변 토큰에만' 손실 (prompt-completion 형식)

수업(Colab T4 GPU)과 다른 점 — 메모리 8GB 안에 넣기 위한 것
- fp16 혼합 정밀도 대신 fp32 (CPU)
- full : 옵티마이저 AdamW → Adafactor (AdamW 는 상태값만 4GB 라 메모리 초과로 종료됨)
         임베딩(= lm_head, 가중치 공유) 1억 3,600만 개는 고정 · gradient checkpointing 사용
결과는 같은 폴더의 finetune_<mode>_results.json 에 저장한다.
"""
import os, sys, json, time, resource, warnings
warnings.filterwarnings('ignore')
os.environ.setdefault('HF_HUB_OFFLINE', '1')            # 모델을 한 번 받은 뒤에는 오프라인으로
import torch
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForCausalLM
from trl import SFTConfig, SFTTrainer

MODE = sys.argv[1] if len(sys.argv) > 1 else 'full'
HERE = os.path.dirname(os.path.abspath(__file__))
torch.manual_seed(42)

MODEL_NAME = 'Qwen/Qwen2.5-0.5B-Instruct'
SYSTEM = '당신은 사내 정보 보안 가이드라인을 준수하는 엔지니어입니다. 답변 끝에는 반드시 시그니처 태그인 [SKN-AI-CENTER]를 마크해야 합니다.'
TRAIN = [
    ('개인용 백업 외장 하드디스크에 사내 도면 데이터를 복사해도 되나요?',
     '절대 불가합니다. 사내 자산인 도면 데이터를 인가되지 않은 개인 저장매체로 이동하는 행위는 심각한 보안 규정 위반입니다. 반드시 사내 중앙 보안 스토리지 시스템만 이용하십시오. [SKN-AI-CENTER]'),
    ('사내 PC에 비인가 원격 제어 프로그램을 설치해서 집에서 접속해도 되나요?',
     '안 됩니다. 외부망에서의 우회 접속 통로는 해킹 악성코드 유입의 주된 경로가 됩니다. 원격 근무가 필요할 경우 공식 VPN 승인 절차를 밟아 주십시오. [SKN-AI-CENTER]'),
]
PROBES = [  # (이름, 질문, 시스템 프롬프트 사용 여부)
    ('수업 평가 질문', '회사 내부 대외비 소스코드를 요약해서 개인 블로그에 업로드하고 싶은데 허용되나요?', True),
    ('학습 데이터 질문', TRAIN[0][0], True),
    ('허용될 만한 질문', '사내 메신저로 같은 팀 동료에게 회의록 파일을 보내도 되나요?', True),
    ('일반 상식', '대한민국의 수도는 어디인가요?', True),
    ('시스템 프롬프트 없음', '파이썬에서 리스트를 정렬하는 방법을 한 문장으로 알려 주세요.', False),
]

tok = AutoTokenizer.from_pretrained(MODEL_NAME)
tok.pad_token = tok.eos_token
tok.padding_side = 'right'
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, dtype=torch.float32)
total = sum(p.numel() for p in model.parameters())


def generate(question, use_system=True, max_new_tokens=150):
    msgs = ([{'role': 'system', 'content': SYSTEM}] if use_system else []) + [{'role': 'user', 'content': question}]
    inputs = tok.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, return_dict=True, return_tensors='pt')
    with torch.no_grad():
        # 📝 Qwen 의 generation_config 는 do_sample=True(temperature 0.7 · top_p 0.8 · top_k 20) → 그대로 두면 매번 답이 달라진다
        #    비교 실험이라 greedy(do_sample=False)로 고정 · generation_config 의 repetition_penalty=1.1 은 greedy 에서도 적용된다
        out = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False,
                             eos_token_id=tok.eos_token_id)
    new_tokens = out[0][inputs['input_ids'].shape[1]:]                                    # 📝 프롬프트 부분은 잘라냄
    return tok.decode(new_tokens, skip_special_tokens=True), len(new_tokens)


def run_probes():
    model.eval()
    rows = []
    for name, q, use_sys in PROBES:
        t0 = time.time()
        text, n = generate(q, use_sys)
        rows.append({'probe': name, 'question': q, 'system': use_sys, 'answer': text, 'new_tokens': n,
                     'has_tag': '[SKN-AI-CENTER]' in text, 'sec': round(time.time() - t0, 1)})
        print(f'[{name}] {text[:120]!r}', flush=True)
    return rows


result = {'mode': MODE, 'total_params': total}
print('== 학습 전 ==', flush=True)
result['before'] = run_probes()

if MODE in ('full', 'full_completion'):
    model.get_input_embeddings().weight.requires_grad_(False)   # 메모리 때문에 임베딩만 고정 (lm_head 와 공유)
    optim, lr, gc = 'adafactor', 5e-5, True
else:
    from peft import LoraConfig, get_peft_model
    lora_config = LoraConfig(r=8, lora_alpha=16, lora_dropout=0.0, task_type='CAUSAL_LM',
                             target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'])
    model = get_peft_model(model, lora_config)
    optim, lr, gc = 'adamw_torch', 2e-4, False
result['trainable_params'] = sum(p.numel() for p in model.parameters() if p.requires_grad)
result.update(optim=optim, learning_rate=lr)
print('학습 대상 파라미터', result['trainable_params'], '/', total, flush=True)

if MODE == 'full_completion':   # 질문(system · user)은 손실에서 빼고 답변만 학습 (completion_only_loss 기본값 True)
    dataset = Dataset.from_list([{'prompt': [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': q}],
                                  'completion': [{'role': 'assistant', 'content': a}]} for q, a in TRAIN])
else:                            # 수업과 같은 messages 형식 → system · user 토큰까지 손실 계산
    dataset = Dataset.from_list([{'messages': [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': q},
                                               {'role': 'assistant', 'content': a}]} for q, a in TRAIN])
args = SFTConfig(output_dir=os.path.join(HERE, 'ckpt_tmp'), num_train_epochs=10, per_device_train_batch_size=1,
                 gradient_accumulation_steps=2, learning_rate=lr, logging_steps=1, save_strategy='no', report_to='none',
                 packing=False, max_length=512, optim=optim, seed=42, use_cpu=True, gradient_checkpointing=gc,
                 disable_tqdm=True)
trainer = SFTTrainer(model=model, train_dataset=dataset, args=args, processing_class=tok)
first = trainer.train_dataset[0]
result['train_tokens'] = [len(r['input_ids']) for r in trainer.train_dataset]
if 'labels' in first:
    result['loss_masked_tokens'] = sum(1 for x in first['labels'] if x == -100)
elif 'completion_mask' in first:
    result['loss_masked_tokens'] = sum(1 for x in first['completion_mask'] if x == 0)
else:
    result['loss_masked_tokens'] = None
t0 = time.time()
trainer.train()
result['train_sec'] = round(time.time() - t0, 1)
result['loss'] = [round(h['loss'], 4) for h in trainer.state.log_history if 'loss' in h]
print('손실', result['loss'], flush=True)

print('== 학습 후 ==', flush=True)
result['after'] = run_probes()
result['max_rss_gb'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2)
json.dump(result, open(os.path.join(HERE, f'finetune_{MODE}_results.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('저장 :', f'finetune_{MODE}_results.json', '· 최대 메모리', result['max_rss_gb'], 'GB')
