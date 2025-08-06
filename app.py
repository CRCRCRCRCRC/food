import os
from flask import Flask, request, render_template, jsonify
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

@app.route('/')
def index():
    """Renders the main page."""
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    """Handles the recommendation API request."""
    try:
        client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        data = request.get_json()

        # 獲取所有表單欄位
        cuisine = data.get('cuisine', '不指定')
        ingredients = data.get('ingredients', '不指定')
        flavor = data.get('flavor', '不指定')
        heaviness = data.get('heaviness', '不指定')
        cooking_method = data.get('cooking_method', '不指定')
        servings = data.get('servings', 1)

        prompt = f"""
請尋找"一樣"符合以下條件的餐點:
菜系: {cuisine}
食材: {ingredients}
口味: {flavor}
口味濃淡: {heaviness}
烹飪方式: {cooking_method}
份量: {servings} 人份

請在"餐點製作材料"中，為 {servings} 人份的量，明確標註每一個食材的精準用量(例如: 100克、2湯匙)。
如果所有條件均為'不指定'，請隨機推薦一道廣受歡迎的餐點。
並且嚴格以以下的格式輸出，不要添加任何其他文字
# 餐點名稱
## 餐點簡單介紹

### 餐點製作材料

- 材料一 (精準的量)
- 材料二 (精準的量)
- ......
### 餐點製作流程

祝您用餐愉快!
        """

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
        )
        
        recommendation_text = response.choices[0].message.content
        return jsonify({'recommendation': recommendation_text, 'error': None})

    except Exception as e:
        print(f"An error occurred: {e}")
        error_message = f"與 OpenAI 通訊時發生錯誤，請檢查您的 API 金鑰或網路連線。錯誤詳情: {e}"
        return jsonify({'recommendation': None, 'error': error_message}), 500

if __name__ == '__main__':
    app.run(debug=True)