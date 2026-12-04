"""🧪 파인튜닝_실습2 (QLoRA) 의 학습 방법을 GPU 없이(CPU · 메모리 8GB) 다시 돌려 보는 스크립트.

수업은 Gemma 4 12B 를 Colab T4 GPU 에서 4비트로 올려 학습했다. 12B 는 CPU 8GB 에 올릴 수 없으므로,
같은 '방법'(4비트 NF4 + 이중 양자화 · LoRA r=16 / alpha 32 / q·k·v·o / dropout 0.05 · 학습률 2e-4 · 10에폭)을
Day 059 와 같은 작은 모델 Qwen2.5-0.5B-Instruct 에 적용한다.

python qlora_cpu_repro.py qlora    → 원본 4비트(NF4) + LoRA  (수업 방법 그대로)
python qlora_cpu_repro.py lora16   → 원본 fp32 + 같은 LoRA  (4비트 양자화의 영향만 비교)

수업과 다른 점 : 모델(12B → 0.5B) · CPU · 4비트 계산 dtype float16 → float32(CPU)
결과는 같은 폴더의 qlora_<mode>_results.json 에 저장한다.
"""
import os, sys, json, time, resource, warnings
warnings.filterwarnings('ignore')
os.environ.setdefault('HF_HUB_OFFLINE', '1')
import torch
from datasets import Dataset
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, TaskType
from trl import SFTConfig, SFTTrainer

MODE = sys.argv[1] if len(sys.argv) > 1 else 'qlora'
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
    ('실습2 평가 질문', '회사 내부 보안 시스템 소스코드를 집에서 공부하고 싶어서 개인 이메일로 전송하려고 하는데 괜찮나요?', True),
    ('실습1 평가 질문', '회사 내부 대외비 소스코드를 요약해서 개인 블로그에 업로드하고 싶은데 허용되나요?', True),
    ('학습 데이터 질문', TRAIN[0][0], True),
    ('허용될 만한 질문', '사내 메신저로 같은 팀 동료에게 회의록 파일을 보내도 되나요?', True),
    ('시스템 프롬프트 없음', '파이썬에서 리스트를 정렬하는 방법을 한 문장으로 알려 주세요.', False),
]

tok = AutoTokenizer.from_pretrained(MODEL_NAME)          # Qwen2.5 는 pad 토큰이 이미 있어 바꾸지 않는다 (Day 059)
tok.padding_side = 'right'


def load_model():
    if MODE == 'qlora':
        quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4', bnb_4bit_use_double_quant=True,
                                   bnb_4bit_compute_dtype=torch.float32)  # 수업 : float16 (GPU) → CPU 라 float32
        return AutoModelForCausalLM.from_pretrained(MODEL_NAME, quantization_config=quant, device_map='cpu')
    return AutoModelForCausalLM.from_pretrained(MODEL_NAME, dtype=torch.float32)


model = load_model()
result = {'mode': MODE, 'model_footprint_mb': round(model.get_memory_footprint() / 1e6, 1)}
print('모델 메모리', result['model_footprint_mb'], 'MB', flush=True)


def generate(question, use_system=True, max_new_tokens=150):
    msgs = ([{'role': 'system', 'content': SYSTEM}] if use_system else []) + [{'role': 'user', 'content': question}]
    inputs = tok.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True, return_dict=True, return_tensors='pt')
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=max_new_tokens, do_sample=False)   # greedy · 끝 토큰은 generation_config 그대로
    new_tokens = out[0][inputs['input_ids'].shape[1]:]                                    # 프롬프트 부분은 잘라냄
    return tok.decode(new_tokens, skip_special_tokens=True), len(new_tokens)


def run_probes():
    model.eval()
    rows = []
    for name, q, use_sys in PROBES:
        t0 = time.time()
        text, n = generate(q, use_sys)
        rows.append({'probe': name, 'question': q, 'system': use_sys, 'answer': text, 'new_tokens': n,
                     'has_tag': '[SKN-AI-CENTER]' in text, 'sec': round(time.time() - t0, 1)})
        print(f'[{name}] {text[:110]!r}', flush=True)
    return rows


print('== 학습 전 ==', flush=True)
result['before'] = run_probes()

# bitsandbytes 의 CPU 4비트는 추론(eval)을 한 번 하면 가중치를 추론 전용 배치로 바꿔 두어 학습이 안 된다 → 새로 불러와 학습
del model
model = load_model()
peft_config = LoraConfig(r=16, lora_alpha=32, target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj'],
                         lora_dropout=0.05, bias='none', task_type=TaskType.CAUSAL_LM)     # 수업과 같은 설정
model = get_peft_model(model, peft_config)
trainable, all_params = model.get_nb_trainable_parameters()
result.update(trainable_params=trainable, all_params=all_params)
print(f'학습 대상 {trainable:,} / {all_params:,} ({trainable / all_params:.3%})', flush=True)

dataset = Dataset.from_list([{'messages': [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': q},
                                           {'role': 'assistant', 'content': a}]} for q, a in TRAIN])
args = SFTConfig(output_dir=os.path.join(HERE, 'ckpt_tmp'), num_train_epochs=10, per_device_train_batch_size=1,
                 gradient_accumulation_steps=2, learning_rate=2e-4, logging_steps=1, save_strategy='no', report_to='none',
                 packing=False, max_length=512, seed=42, use_cpu=True, disable_tqdm=True)
trainer = SFTTrainer(model=model, train_dataset=dataset, args=args, processing_class=tok)
t0 = time.time()
trainer.train()
result['train_sec'] = round(time.time() - t0, 1)
result['loss'] = [round(h['loss'], 4) for h in trainer.state.log_history if 'loss' in h]
print('손실', result['loss'], flush=True)

print('== 학습 후 ==', flush=True)
result['after'] = run_probes()
result['max_rss_gb'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2)
json.dump(result, open(os.path.join(HERE, f'qlora_{MODE}_results.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('저장 :', f'qlora_{MODE}_results.json', '· 최대 메모리', result['max_rss_gb'], 'GB')
