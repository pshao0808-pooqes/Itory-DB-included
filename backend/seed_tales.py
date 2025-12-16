import os
import json
from sqlalchemy.orm import Session
from database import SessionLocal, engine, Base
from models import tale
from utils.firebase_tale import save_tale_to_firestore
import firebase_admin
from firebase_admin import credentials, firestore

# [Mac/DNS 이슈 해결] gRPC 설정
os.environ["GRPC_DNS_RESOLVER"] = "native"
os.environ["GRPC_IPV6_LOOPBACK_AVAILABLE"] = "0"

# 1) 서비스 계정 키 경로
current_dir = os.path.dirname(os.path.abspath(__file__))
cred_path = os.path.join(current_dir, "config", "serviceAccountKey.json")

if not os.path.exists(cred_path):
    print(f"Error: Service account key not found at {cred_path}")
    exit(1)

cred = credentials.Certificate(cred_path)

# 2) Firebase 앱 초기화
if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

db = firestore.client()

# 3) Firestore에 넣을 데이터 리스트
tales_data = [
  {
    "tale_id": "T0001",
    "title": "토끼와 거북이",
    "structures": {
      "act1": {
        "original_prompt": "넓은 초원에 빠르기로 유명한 토끼와 느리지만 성실한 거북이가 살고 있었다. 토끼는 자신의 빠른 발을 자랑하며 거북이를 자주 놀렸고, 거북이는 묵묵히 참고 있었다. 어느 날 토끼의 놀림이 심해지자 거북이는 조용히 시합을 제안했다. 주변의 동물들은 두 친구의 대결에 관심을 보이기 시작했다.",
        "setting": "숲과 초원이 있는 자연 마을"
      }
    }
  },
  {
    "tale_id": "T0002",
    "title": "해와 달이 된 오누이",
    "structures": {
      "act1": {
        "original_prompt": "착한 오누이는 어머니와 함께 살며 서로를 의지했다. 어느 날 어머니가 장에 갔다가 돌아오지 않아 두 아이는 걱정스러운 마음으로 해가 저무는 산길을 바라보았다. 마을에서는 무서운 호랑이가 나타났다는 소문이 돌아 불안은 더욱 커졌다. 오누이는 서로 손을 꼭 잡은 채 어머니를 기다렸다.",
        "setting": "어둑해지는 시골 산길과 작은 집"
      }
    }
  },
  {
    "tale_id": "T0003",
    "title": "흥부와 놀부",
    "structures": {
      "act1": {
        "original_prompt": "착하고 인정 많은 흥부는 가난하게 살면서도 늘 남을 도왔다. 형 놀부는 욕심이 많아 흥부에게 험한 말만 했다. 어느 날 흥부는 처마 밑에서 날개가 부러진 제비를 발견하고 안쓰러운 마음에 정성껏 치료해 주었다. 제비는 흥부의 정성에 힘입어 조금씩 회복되기 시작했다.",
        "setting": "조선시대 시골 마을의 초가집"
      }
    }
  },
  {
    "tale_id": "T0004",
    "title": "선녀와 나무꾼",
    "structures": {
      "act1": {
        "original_prompt": "숲에서 나무를 하던 나무꾼은 잠시 쉬려고 연못가에 들렀다. 그때 하늘에서 선녀들이 내려와 물놀이를 하는 놀라운 장면을 보게 되었다. 선녀들은 아름다운 노래를 부르며 연못에서 즐겁게 놀고 있었다. 나무꾼은 숨을 죽인 채 그 장면을 바라보았다.",
        "setting": "산속 깊은 연못 주변"
      }
    }
  },
  {
    "tale_id": "T0005",
    "title": "콩쥐팥쥐",
    "structures": {
      "act1": {
        "original_prompt": "어머니를 잃고 계모와 팥쥐에게 구박받으며 지내는 콩쥐는 매일 손이 아프도록 힘든 일을 했다. 하지만 콩쥐는 항상 착하고 성실하게 일을 해냈다. 그런 어느 날 마을에서 큰 잔치가 열린다는 소식이 들렸지만 콩쥐는 참석할 수 있을지 걱정이 컸다.",
        "setting": "작은 초가집과 흙마당"
      }
    }
  },
  {
    "tale_id": "T0006",
    "title": "금도끼 은도끼",
    "structures": {
      "act1": {
        "original_prompt": "성실한 나무꾼은 산에서 나무를 하던 중 실수로 자신의 쇠도끼를 깊은 연못에 빠뜨리고 말았다. 도끼를 잃어버린 그는 낙심한 채 연못가에서 고민하고 있었다. 그때 갑자기 물결이 흔들리며 신비한 산신령이 나타났다.",
        "setting": "산 속 신비로운 연못"
      }
    }
  },
  {
    "tale_id": "T0007",
    "title": "별주부전",
    "structures": {
      "act1": {
        "original_prompt": "용왕이 알 수 없는 병에 걸려 괴로워하고 있었다. 용궁의 신하들은 용왕을 살릴 방법을 찾던 중, 토끼의 간이 필요하다는 이야기를 듣게 되었다. 결국 영리한 별주부가 뭍으로 나가 토끼를 데려오는 임무를 맡게 되었다.",
        "setting": "화려한 용궁 깊은 곳"
      }
    }
  },
  {
    "tale_id": "T0008",
    "title": "방귀쟁이 며느리",
    "structures": {
      "act1": {
        "original_prompt": "방귀를 유난히 세게 뀌는 며느리는 자신의 비밀이 시댁에 알려질까 걱정하며 생활하고 있었다. 시댁 식구들 역시 며느리의 비밀을 눈치채지 못한 채 조마조마해했다. 어느 날 며느리는 시댁에서 중요한 일을 도와야 하는 상황에 놓이게 되었다.",
        "setting": "시골 농가의 넓은 마당"
      }
    }
  },
  {
    "tale_id": "T0009",
    "title": "여우와 두루미",
    "structures": {
      "act1": {
        "original_prompt": "장난을 좋아하는 여우는 두루미를 집으로 초대해 식사를 대접했다. 하지만 여우는 두루미가 먹기 힘든 납작한 접시에 음식을 담아 내놓았다. 두루미는 난처했지만 예의를 지켜 조용히 자리를 지켰다.",
        "setting": "숲속 여우의 오두막"
      }
    }
  },
  {
    "tale_id": "T0010",
    "title": "잭과 콩나무",
    "structures": {
      "act1": {
        "original_prompt": "가난한 잭과 어머니는 가진 소 한 마리를 팔아 생활비를 마련하려고 시장으로 향했다. 가는 길에 잭은 이상한 노인을 만나 신비한 콩을 제안받는다. 잭은 고민 끝에 소를 콩과 바꾸기로 결정했다.",
        "setting": "작은 시골 마을과 시장가는 길"
      }
    }
  },
  {
    "tale_id": "T0011",
    "title": "도깨비 감투",
    "structures": {
      "act1": {
        "original_prompt": "숲을 지나던 총각은 이상한 소리를 따라가다 도깨비들이 감투를 쓰고 장난치는 모습을 발견했다. 총각은 도깨비들이 가진 감투가 신비한 능력을 가진 물건이라는 것을 알게 되었다.",
        "setting": "어두운 숲속 공터"
      }
    }
  },
  {
    "tale_id": "T0012",
    "title": "혹부리 영감",
    "structures": {
      "act1": {
        "original_prompt": "착한 혹부리 영감은 장을 보고 돌아오던 중 폭우를 피해 빈집에 들어갔다. 그는 낡은 집에서 쉬던 중 특정한 소리를 듣고 호기심을 느끼기 시작했다.",
        "setting": "산속 오래된 빈집"
      }
    }
  },
  {
    "tale_id": "T0013",
    "title": "빨간 부채 파란 부채",
    "structures": {
      "act1": {
        "original_prompt": "나무꾼은 산에서 나무를 하던 중 빨간 부채와 파란 부채가 놓여 있는 신비로운 자리를 발견했다. 그는 부채들이 평범한 물건이 아니라는 느낌을 받았다.",
        "setting": "산속 비밀스러운 공간"
      }
    }
  },
  {
    "tale_id": "T0014",
    "title": "고양이와 쥐",
    "structures": {
      "act1": {
        "original_prompt": "같은 집에 사는 고양이와 쥐들은 오랫동안 사이가 좋지 않았다. 쥐들은 고양이에게 늘 쫓기기만 하던 생활을 끝내기 위해 회의를 열었다.",
        "setting": "고양이와 쥐가 함께 사는 창고"
      }
    }
  },
  {
    "tale_id": "T0015",
    "title": "방귀쟁이 거인을 쫓아내다",
    "structures": {
      "act1": {
        "original_prompt": "마을에 사나운 거인이 나타나 사람들은 두려움에 떨었다. 하지만 마을에는 남들이 모르는 특별한 능력을 가진 방귀쟁이가 있었다. 사람들은 방귀쟁이에 작은 희망을 걸기 시작했다.",
        "setting": "숲 근처 작은 마을"
      }
    }
  },
  {
    "tale_id": "T0016",
    "title": "호랑이와 곶감",
    "structures": {
      "act1": {
        "original_prompt": "먹을 것을 찾아 마을에 내려온 호랑이는 어느 집에서 울고 있는 아이의 소리를 들었다. 그러나 아이는 호랑이보다 곶감을 무서워한다는 말을 하자 호랑이는 오해를 하게 된다.",
        "setting": "깊은 산속 마을 집"
      }
    }
  },
  {
    "tale_id": "T0017",
    "title": "임금님 귀는 당나귀 귀",
    "structures": {
      "act1": {
        "original_prompt": "임금님은 남모르게 당나귀처럼 긴 귀를 가지고 있었다. 이 비밀을 아는 사람은 오직 임금님의 머리를 손질하는 이발사뿐이었다. 이발사는 비밀을 지키기 위해 마음속에서 큰 갈등을 겪고 있었다.",
        "setting": "궁궐 이발사의 작은 방"
      }
    }
  },
  {
    "tale_id": "T0018",
    "title": "도깨비가 데려간 세 딸",
    "structures": {
      "act1": {
        "original_prompt": "한 마을에서 세 딸이 차례대로 숲속에서 사라지는 일이 있었다. 사람들은 도깨비가 데려갔다는 소문에 두려움에 떨기 시작했다.",
        "setting": "숲 근처 작은 마을"
      }
    }
  },
  {
    "tale_id": "T0019",
    "title": "젊어지는 샘물",
    "structures": {
      "act1": {
        "original_prompt": "노부부는 젊어지는 신비한 샘물이 있다는 이야기를 듣고 샘물을 찾아 산속으로 향했다. 그들은 긴 여정 끝에 전설 속 샘물이 있다는 장소에 도착했다.",
        "setting": "산속 깊은 샘물 자리"
      }
    }
  },
  {
    "tale_id": "T0020",
    "title": "도깨비 방망이",
    "structures": {
      "act1": {
        "original_prompt": "착하지만 가난한 총각은 산에서 길을 잃었다가 도깨비들이 잔치를 벌이는 광경을 목격했다. 그는 도깨비들이 가진 방망이가 신비한 능력을 가지고 있음을 깨닫게 되었다.",
        "setting": "도깨비들이 노는 잔치 장소"
      }
    }
  }
]

# 4) Firestore에 저장
print(f"총 {len(tales_data)}개의 동화 데이터를 저장합니다...")

for tale in tales_data:
    try:
        db.collection("TALE_STRUCTURES_NS").document(tale["tale_id"]).set(tale)
        print(f"[{tale['tale_id']}] {tale['title']} 저장 완료")
    except Exception as e:
        print(f"[{tale['tale_id']}] 저장 실패: {e}")

print("모든 작업 완료!")
