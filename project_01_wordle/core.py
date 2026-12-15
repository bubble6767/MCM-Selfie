from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
#从excel表格中得到原始数据
ROOT = Path.cwd()
OUT = ROOT / 'output'
OUT.mkdir(parents=True, exist_ok=True)
raw = pd.read_excel(ROOT / 'data_set' / 'wordle_original.xlsx', header=1)
raw.head()

#检查数据结构 是否存在需要处理
df = raw.copy()
df = df.loc[:, ~df.columns.astype(str).str.startswith('Unnamed:')]
df.columns = df.columns.astype(str).str.strip().str.replace(r'\s+', ' ', regex=True)
df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
for col in ['Number of reported results', 'Number in hard mode']:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df = df.sort_values('Date').reset_index(drop=True)

print('行数、列数：', df.shape)
print('日期范围：', df['Date'].min(), '至', df['Date'].max())
print('各列缺失数量：\n', df.isna().sum())
print('重复日期数量：', df['Date'].duplicated().sum())
bad = df[
    df['Date'].isna()
    | df['Number of reported results'].isna()
    | df['Number in hard mode'].isna()
    | (df['Number of reported results'] <= 0)
    | (df['Number in hard mode'] < 0)
    | (df['Number in hard mode'] > df['Number of reported results'])
]
print('需检查的关键异常行数：', len(bad))
print(bad)
if len(bad) or df['Date'].duplicated().any():
    raise ValueError('先检查上述异常，再继续分析')

df.to_csv(OUT / 'checked_data.csv', index=False, encoding='utf-8-sig')


# 数据可视化
count = df['Number of reported results']
trend = count.rolling(7, min_periods=7).mean()

fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(df['Date'], count, alpha=0.4, label='Daily reported results')
ax.plot(df['Date'], trend, linewidth=2, label='7-observation rolling mean')
ax.set(xlabel='Date', ylabel='Reported results', title='Wordle: daily reported results')
ax.legend()
ax.grid(alpha=0.2)
fig.autofmt_xdate()
fig.tight_layout()
fig.savefig(OUT / '01_reported_results.png', dpi=180)
plt.show()

print(df.nlargest(5, 'Number of reported results')[
    ['Date', 'Word', 'Number of reported results']
])

