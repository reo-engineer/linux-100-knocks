#!/usr/bin/env python3
"""Generate PDFs for Linux 100 Knocks using Chrome headless."""
import subprocess
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOCS_DIR = os.path.join(BASE_DIR, "docs")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&display=swap');
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    font-family: "Hiragino Kaku Gothic ProN", "Hiragino Sans", "Yu Gothic", sans-serif;
    font-size: 10.5pt;
    line-height: 1.8;
    color: #1a1a1a;
    background: #fff;
    padding: 0;
  }
  .cover {
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    height: 100vh;
    page-break-after: always;
    background: #fff;
    text-align: center;
    padding: 60px;
  }
  .cover-badge {
    display: inline-block;
    background: #1a1a1a;
    color: #fff;
    font-size: 9pt;
    letter-spacing: 0.2em;
    padding: 4px 16px;
    border-radius: 2px;
    margin-bottom: 40px;
    text-transform: uppercase;
  }
  .cover h1 {
    font-size: 42pt;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #1a1a1a;
    line-height: 1.1;
    margin-bottom: 24px;
  }
  .cover h1 span { color: #444; }
  .cover .subtitle {
    font-size: 13pt;
    color: #555;
    font-weight: 400;
    line-height: 1.6;
    margin-bottom: 60px;
    max-width: 460px;
  }
  .cover-meta {
    font-size: 9pt;
    color: #999;
    letter-spacing: 0.05em;
  }
  .cover-divider {
    width: 48px;
    height: 2px;
    background: #1a1a1a;
    margin: 32px auto;
  }
  .toc {
    padding: 60px 80px;
    page-break-after: always;
  }
  .toc h2 {
    font-size: 18pt;
    font-weight: 700;
    margin-bottom: 32px;
    padding-bottom: 12px;
    border-bottom: 2px solid #1a1a1a;
  }
  .toc table {
    width: 100%;
    border-collapse: collapse;
  }
  .toc td {
    padding: 8px 4px;
    font-size: 10pt;
    border-bottom: 1px solid #eee;
  }
  .toc td:first-child { width: 60px; color: #666; }
  .toc td:nth-child(3) { text-align: right; color: #999; font-size: 9pt; }
  .level-badge {
    display: inline-block;
    font-size: 8pt;
    padding: 1px 6px;
    border-radius: 10px;
    background: #f0f0f0;
    color: #555;
  }
  .level-beginner { background: #e8f4e8; color: #2d7a2d; }
  .level-intermediate { background: #fff3e0; color: #e65100; }
  .level-advanced { background: #fce4ec; color: #c62828; }
  .content { padding: 48px 80px; }
  .chapter {
    page-break-before: always;
    margin-bottom: 0;
  }
  .chapter:first-child { page-break-before: avoid; }
  .chapter-header {
    background: #1a1a1a;
    color: #fff;
    padding: 20px 32px;
    margin: 0 -80px 36px;
    display: flex;
    align-items: center;
    gap: 16px;
  }
  .chapter-num {
    font-size: 9pt;
    letter-spacing: 0.2em;
    opacity: 0.6;
    text-transform: uppercase;
  }
  .chapter-title {
    font-size: 16pt;
    font-weight: 700;
  }
  .chapter-commands {
    font-size: 8.5pt;
    opacity: 0.5;
    margin-left: auto;
    letter-spacing: 0.05em;
  }
  .question {
    margin-bottom: 20px;
    display: flex;
    gap: 16px;
    align-items: flex-start;
  }
  .q-num {
    flex-shrink: 0;
    width: 36px;
    height: 36px;
    background: #1a1a1a;
    color: #fff;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 9pt;
    font-weight: 700;
  }
  .q-num.beginner { background: #2d7a2d; }
  .q-num.intermediate { background: #e65100; }
  .q-num.advanced { background: #c62828; }
  .q-body {
    flex: 1;
    padding: 10px 16px;
    background: #f8f8f8;
    border-left: 3px solid #1a1a1a;
    border-radius: 0 4px 4px 0;
    font-size: 10.5pt;
  }
  .q-body.beginner { border-color: #2d7a2d; }
  .q-body.intermediate { border-color: #e65100; }
  .q-body.advanced { border-color: #c62828; }
  /* Answer styles */
  .answer {
    margin-bottom: 36px;
    page-break-inside: avoid;
  }
  .answer-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }
  .a-num {
    flex-shrink: 0;
    width: 40px;
    height: 40px;
    background: #1a1a1a;
    color: #fff;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 9.5pt;
    font-weight: 700;
  }
  .a-question-text {
    font-size: 11pt;
    font-weight: 700;
    color: #1a1a1a;
  }
  .code-block {
    background: #1a1a1a;
    color: #e8e8e8;
    padding: 16px 20px;
    border-radius: 6px;
    font-family: "SF Mono", "Menlo", "Monaco", "Courier New", monospace;
    font-size: 10pt;
    line-height: 1.6;
    margin: 10px 0;
    overflow: hidden;
  }
  .code-block .comment { color: #6a9955; }
  .explanation {
    background: #f8f8f8;
    border-left: 3px solid #ddd;
    padding: 10px 16px;
    margin-top: 8px;
    font-size: 9.5pt;
    color: #444;
    line-height: 1.7;
    border-radius: 0 4px 4px 0;
  }
  .footer-note {
    page-break-before: always;
    padding: 80px;
    text-align: center;
  }
  .footer-note h2 {
    font-size: 22pt;
    font-weight: 700;
    margin-bottom: 24px;
  }
  .footer-note p {
    font-size: 11pt;
    color: #555;
    line-height: 1.8;
    margin-bottom: 12px;
  }
  .footer-note .courses {
    margin: 32px auto;
    max-width: 400px;
    text-align: left;
    background: #f8f8f8;
    padding: 24px 32px;
    border-radius: 8px;
  }
  .footer-note .courses li {
    padding: 6px 0;
    font-size: 11pt;
    border-bottom: 1px solid #eee;
    list-style: none;
  }
  .footer-note .courses li:before { content: "→ "; color: #999; }
  .footer-note .link {
    margin-top: 24px;
    font-weight: 700;
    font-size: 12pt;
    color: #1a1a1a;
  }
  @media print {
    body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  }
</style>
"""

QUESTIONS_HTML = """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>Linux 100 Knocks — 問題集</title>
""" + CSS + """
</head>
<body>

<!-- 表紙 -->
<div class="cover">
  <div class="cover-badge">Exercise Book</div>
  <h1>Linux<br><span>100 Knocks</span></h1>
  <div class="cover-divider"></div>
  <div class="subtitle">未経験から実務レベルへ進む<br>Linuxコマンド練習帳</div>
  <div class="cover-meta">問題集 — Questions Edition</div>
</div>

<!-- 目次 -->
<div class="toc">
  <h2>目次</h2>
  <table>
    <tr><td>第1章</td><td>基本操作 <span class="level-badge level-beginner">初級</span></td><td>Q1〜10</td></tr>
    <tr><td>第2章</td><td>ファイル・ディレクトリ操作 <span class="level-badge level-beginner">初級</span></td><td>Q11〜25</td></tr>
    <tr><td>第3章</td><td>システム情報確認 <span class="level-badge level-beginner">初級</span></td><td>Q26〜30</td></tr>
    <tr><td>第4章</td><td>テキスト検索・加工 <span class="level-badge level-intermediate">中級</span></td><td>Q31〜45</td></tr>
    <tr><td>第5章</td><td>ファイル検索・権限管理 <span class="level-badge level-intermediate">中級</span></td><td>Q46〜56</td></tr>
    <tr><td>第6章</td><td>プロセス管理 <span class="level-badge level-intermediate">中級</span></td><td>Q57〜64</td></tr>
    <tr><td>第7章</td><td>ネットワーク確認 <span class="level-badge level-intermediate">中級</span></td><td>Q65〜70</td></tr>
    <tr><td>第8章</td><td>圧縮・アーカイブ・容量確認 <span class="level-badge level-intermediate">中級</span></td><td>Q71〜78</td></tr>
    <tr><td>第9章</td><td>ログ・ネットワーク調査 <span class="level-badge level-advanced">応用</span></td><td>Q79〜83</td></tr>
    <tr><td>第10章</td><td>ユーザー・グループ <span class="level-badge level-intermediate">中級</span></td><td>Q84〜85</td></tr>
    <tr><td>第11章</td><td>ログ集計・運用調査 <span class="level-badge level-advanced">応用</span></td><td>Q86〜89</td></tr>
    <tr><td>第12章</td><td>実務想定問題 <span class="level-badge level-advanced">応用</span></td><td>Q90〜100</td></tr>
  </table>
  <br>
  <table>
    <tr><td><span class="level-badge level-beginner">★☆☆ 初級</span></td><td>Q1〜30 &nbsp; 完全初心者向け（基本コマンドの使い方）</td></tr>
    <tr><td><span class="level-badge level-intermediate">★★☆ 中級</span></td><td>Q31〜70 &nbsp; 現場基本レベル（コマンドの組み合わせ）</td></tr>
    <tr><td><span class="level-badge level-advanced">★★★ 応用</span></td><td>Q71〜100 &nbsp; 実務応用（ログ調査・障害対応）</td></tr>
  </table>
</div>

<!-- 問題本文 -->
<div class="content">

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 01</div>
    <div class="chapter-title">基本操作</div>
  </div>
  <div class="chapter-commands">pwd / cd / ls / clear / history / echo / man</div>
</div>

<div class="question"><div class="q-num beginner">1</div><div class="q-body beginner">現在いるディレクトリのパスを表示せよ。</div></div>
<div class="question"><div class="q-num beginner">2</div><div class="q-body beginner">ホームディレクトリへ移動せよ。</div></div>
<div class="question"><div class="q-num beginner">3</div><div class="q-body beginner">カレントディレクトリのファイルとディレクトリの一覧を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">4</div><div class="q-body beginner">隠しファイル（<code>.</code> で始まるファイル）を含めて一覧を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">5</div><div class="q-body beginner">権限・所有者・サイズ・更新日時を含む詳細な一覧を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">6</div><div class="q-body beginner">隠しファイルを含めた詳細一覧を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">7</div><div class="q-body beginner">画面の表示をクリアせよ。</div></div>
<div class="question"><div class="q-num beginner">8</div><div class="q-body beginner">過去に実行したコマンドの履歴を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">9</div><div class="q-body beginner">ターミナルに <code>Hello, Linux!</code> と表示せよ。</div></div>
<div class="question"><div class="q-num beginner">10</div><div class="q-body beginner"><code>ls</code> コマンドのマニュアル（使い方）を表示せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 02</div>
    <div class="chapter-title">ファイル・ディレクトリ操作</div>
  </div>
  <div class="chapter-commands">touch / mkdir / cp / mv / rm / find / ln</div>
</div>

<div class="question"><div class="q-num beginner">11</div><div class="q-body beginner"><code>test.txt</code> という名前の空のファイルを作成せよ。</div></div>
<div class="question"><div class="q-num beginner">12</div><div class="q-body beginner"><code>mydir</code> という名前のディレクトリを作成せよ。</div></div>
<div class="question"><div class="q-num beginner">13</div><div class="q-body beginner"><code>test.txt</code> を <code>backup.txt</code> という名前でコピーせよ。</div></div>
<div class="question"><div class="q-num beginner">14</div><div class="q-body beginner"><code>backup.txt</code> を <code>mydir/</code> ディレクトリの中へ移動せよ。</div></div>
<div class="question"><div class="q-num beginner">15</div><div class="q-body beginner"><code>test.txt</code> を <code>renamed.txt</code> にリネームせよ。</div></div>
<div class="question"><div class="q-num beginner">16</div><div class="q-body beginner"><code>renamed.txt</code> を削除せよ。</div></div>
<div class="question"><div class="q-num beginner">17</div><div class="q-body beginner"><code>mydir/</code> ディレクトリをその中身ごと削除せよ。</div></div>
<div class="question"><div class="q-num beginner">18</div><div class="q-body beginner"><code>/etc/hostname</code> の内容を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">19</div><div class="q-body beginner"><code>/etc/hosts</code> の内容を行番号付きで表示せよ。</div></div>
<div class="question"><div class="q-num beginner">20</div><div class="q-body beginner"><code>/var/log/syslog</code> の先頭10行を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">21</div><div class="q-body beginner"><code>/var/log/syslog</code> の末尾10行を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">22</div><div class="q-body beginner"><code>/var/log/syslog</code> の行数を数えよ。</div></div>
<div class="question"><div class="q-num beginner">23</div><div class="q-body beginner"><code>/var/log/syslog</code> から <code>error</code> を含む行を検索せよ。</div></div>
<div class="question"><div class="q-num beginner">24</div><div class="q-body beginner"><code>/etc/passwd</code> からユーザー名のみ（コロン区切りの1フィールド目）を抽出せよ。</div></div>
<div class="question"><div class="q-num beginner">25</div><div class="q-body beginner"><code>test.sh</code> に実行権限を付与せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 03</div>
    <div class="chapter-title">システム情報確認</div>
  </div>
  <div class="chapter-commands">whoami / id / df / du / free</div>
</div>

<div class="question"><div class="q-num beginner">26</div><div class="q-body beginner">現在ログイン中のユーザー名を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">27</div><div class="q-body beginner">現在のユーザーのUID・GID・グループ情報を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">28</div><div class="q-body beginner">ディスクの空き容量を人間が読みやすい形式（GB/MB表示）で表示せよ。</div></div>
<div class="question"><div class="q-num beginner">29</div><div class="q-body beginner">カレントディレクトリのディスク使用量を表示せよ。</div></div>
<div class="question"><div class="q-num beginner">30</div><div class="q-body beginner">空きメモリを人間が読みやすい形式（MB/GB表示）で表示せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 04</div>
    <div class="chapter-title">テキスト検索・加工</div>
  </div>
  <div class="chapter-commands">grep / sort / uniq / cut / awk / sed / head / tail / less / wc</div>
</div>

<div class="question"><div class="q-num intermediate">31</div><div class="q-body intermediate"><code>/var/log/syslog</code> の先頭20行を表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">32</div><div class="q-body intermediate"><code>/var/log/syslog</code> の末尾50行を表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">33</div><div class="q-body intermediate"><code>/var/log/syslog</code> をページ送りで閲覧せよ（<code>q</code> で終了できる）。</div></div>
<div class="question"><div class="q-num intermediate">34</div><div class="q-body intermediate"><code>/var/log/syslog</code> の行数・単語数・バイト数をまとめて表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">35</div><div class="q-body intermediate"><code>/var/log/syslog</code> をリアルタイムで監視せよ（更新されるたびに末尾が表示される）。</div></div>
<div class="question"><div class="q-num intermediate">36</div><div class="q-body intermediate"><code>/var/log/syslog</code> から <code>ERROR</code> を大文字・小文字を区別せずに検索せよ。</div></div>
<div class="question"><div class="q-num intermediate">37</div><div class="q-body intermediate"><code>/var/log/syslog</code> から <code>error</code> を含まない行を表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">38</div><div class="q-body intermediate"><code>/var/log/syslog</code> で <code>error</code> にマッチする行の行番号を合わせて表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">39</div><div class="q-body intermediate"><code>/var/log/syslog</code> に <code>error</code> が何行あるかを数えよ。</div></div>
<div class="question"><div class="q-num intermediate">40</div><div class="q-body intermediate"><code>/etc/passwd</code> の行を辞書順にソートして表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">41</div><div class="q-body intermediate"><code>data.txt</code> から重複している行を除いて表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">42</div><div class="q-body intermediate"><code>access.log</code> の1フィールド目（スペース区切り）を全行分表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">43</div><div class="q-body intermediate"><code>access.log</code> から重複を除いたIPアドレスの一覧を表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">44</div><div class="q-body intermediate"><code>/var/log/syslog</code> の <code>error</code> という文字列を <code>ERROR</code> に置換して表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">45</div><div class="q-body intermediate">あるファイルから空行を削除して表示せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 05</div>
    <div class="chapter-title">ファイル検索・権限管理</div>
  </div>
  <div class="chapter-commands">chmod / chown / ls -l / umask / mkdir / find / ln</div>
</div>

<div class="question"><div class="q-num intermediate">46</div><div class="q-body intermediate">親ディレクトリを含めて <code>logs/2024/01</code> というディレクトリ階層を一度に作成せよ。</div></div>
<div class="question"><div class="q-num intermediate">47</div><div class="q-body intermediate"><code>/home</code> 配下にある <code>.txt</code> ファイルを全て検索せよ。</div></div>
<div class="question"><div class="q-num intermediate">48</div><div class="q-body intermediate"><code>/var/log</code> 配下でサイズが1MB以上のファイルを検索せよ。</div></div>
<div class="question"><div class="q-num intermediate">49</div><div class="q-body intermediate">カレントディレクトリ以下で7日以内に更新されたファイルを検索せよ。</div></div>
<div class="question"><div class="q-num intermediate">50</div><div class="q-body intermediate"><code>test.txt</code> へのシンボリックリンク <code>link.txt</code> を作成せよ。</div></div>
<div class="question"><div class="q-num intermediate">51</div><div class="q-body intermediate"><code>test.txt</code> のパーミッションを <code>644</code>（オーナーのみ書き込み可）に設定せよ。</div></div>
<div class="question"><div class="q-num intermediate">52</div><div class="q-body intermediate"><code>mydir/</code> ディレクトリとその配下すべてのパーミッションを <code>755</code> に設定せよ。</div></div>
<div class="question"><div class="q-num intermediate">53</div><div class="q-body intermediate"><code>test.txt</code> の所有者を <code>user1</code> に変更せよ。</div></div>
<div class="question"><div class="q-num intermediate">54</div><div class="q-body intermediate"><code>test.txt</code> の所有者を <code>user1</code>、グループを <code>group1</code> に変更せよ。</div></div>
<div class="question"><div class="q-num intermediate">55</div><div class="q-body intermediate">現在の <code>umask</code> 値を確認せよ。</div></div>
<div class="question"><div class="q-num intermediate">56</div><div class="q-body intermediate"><code>umask</code> を <code>022</code> に設定せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 06</div>
    <div class="chapter-title">プロセス管理</div>
  </div>
  <div class="chapter-commands">ps / top / kill / pkill / jobs / fg / bg</div>
</div>

<div class="question"><div class="q-num intermediate">57</div><div class="q-body intermediate">現在実行中の全プロセスを詳細表示せよ。</div></div>
<div class="question"><div class="q-num intermediate">58</div><div class="q-body intermediate"><code>nginx</code> という名前のプロセスを検索せよ。</div></div>
<div class="question"><div class="q-num intermediate">59</div><div class="q-body intermediate">リアルタイムでプロセスの状態・CPU・メモリ使用率を確認せよ。</div></div>
<div class="question"><div class="q-num intermediate">60</div><div class="q-body intermediate">PID が <code>1234</code> のプロセスを終了（シグナル TERM を送る）せよ。</div></div>
<div class="question"><div class="q-num intermediate">61</div><div class="q-body intermediate">PID が <code>1234</code> のプロセスを強制終了（シグナル KILL を送る）せよ。</div></div>
<div class="question"><div class="q-num intermediate">62</div><div class="q-body intermediate"><code>nginx</code> という名前のプロセスをすべて終了せよ。</div></div>
<div class="question"><div class="q-num intermediate">63</div><div class="q-body intermediate">バックグラウンドで <code>sleep 60</code> を実行し、ジョブ番号を確認せよ。</div></div>
<div class="question"><div class="q-num intermediate">64</div><div class="q-body intermediate">バックグラウンドで動いているジョブをフォアグラウンドに戻せ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 07</div>
    <div class="chapter-title">ネットワーク確認</div>
  </div>
  <div class="chapter-commands">ip / ping / curl / ss / dig</div>
</div>

<div class="question"><div class="q-num intermediate">65</div><div class="q-body intermediate">NICの一覧とそれぞれのIPアドレスを確認せよ。</div></div>
<div class="question"><div class="q-num intermediate">66</div><div class="q-body intermediate">デフォルトゲートウェイを確認せよ。</div></div>
<div class="question"><div class="q-num intermediate">67</div><div class="q-body intermediate"><code>google.com</code> に3回だけ疎通確認（ping）を送れ。</div></div>
<div class="question"><div class="q-num intermediate">68</div><div class="q-body intermediate"><code>https://example.com</code> のHTTPレスポンスボディを取得せよ。</div></div>
<div class="question"><div class="q-num intermediate">69</div><div class="q-body intermediate"><code>curl</code> でHTTPステータスコードだけを取得せよ。</div></div>
<div class="question"><div class="q-num intermediate">70</div><div class="q-body intermediate">現在LISTENしているポートとプロセス名を一覧表示せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 08</div>
    <div class="chapter-title">圧縮・アーカイブ・容量確認</div>
  </div>
  <div class="chapter-commands">tar / gzip / zip / unzip / du</div>
</div>

<div class="question"><div class="q-num advanced">71</div><div class="q-body advanced"><code>mydir/</code> ディレクトリを <code>mydir.tar.gz</code> に圧縮せよ。</div></div>
<div class="question"><div class="q-num advanced">72</div><div class="q-body advanced"><code>mydir.tar.gz</code> を解凍せよ。</div></div>
<div class="question"><div class="q-num advanced">73</div><div class="q-body advanced"><code>mydir.tar.gz</code> の中身を解凍せずに確認せよ。</div></div>
<div class="question"><div class="q-num advanced">74</div><div class="q-body advanced"><code>test.txt</code> を gzip で圧縮せよ。</div></div>
<div class="question"><div class="q-num advanced">75</div><div class="q-body advanced"><code>test.txt.gz</code> を解凍せよ。</div></div>
<div class="question"><div class="q-num advanced">76</div><div class="q-body advanced"><code>mydir/</code> を <code>mydir.zip</code> に圧縮せよ。</div></div>
<div class="question"><div class="q-num advanced">77</div><div class="q-body advanced"><code>/var/log</code> 配下の各ディレクトリの容量を一覧表示せよ。</div></div>
<div class="question"><div class="q-num advanced">78</div><div class="q-body advanced"><code>/var/log</code> 配下で最も容量の大きいファイルを探せ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 09</div>
    <div class="chapter-title">ログ・ネットワーク調査</div>
  </div>
  <div class="chapter-commands">journalctl / ss / grep / dig</div>
</div>

<div class="question"><div class="q-num advanced">79</div><div class="q-body advanced">systemdのジャーナルログの最新100行を確認せよ。</div></div>
<div class="question"><div class="q-num advanced">80</div><div class="q-body advanced"><code>nginx</code> サービスのログのみを確認せよ。</div></div>
<div class="question"><div class="q-num advanced">81</div><div class="q-body advanced">80番ポートでLISTENしているプロセスを特定せよ。</div></div>
<div class="question"><div class="q-num advanced">82</div><div class="q-body advanced"><code>/var/log/auth.log</code> からSSHログイン失敗のログを抽出せよ。</div></div>
<div class="question"><div class="q-num advanced">83</div><div class="q-body advanced"><code>google.com</code> の名前解決結果を確認せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 10</div>
    <div class="chapter-title">ユーザー・グループ</div>
  </div>
  <div class="chapter-commands">whoami / id / groups / sudo</div>
</div>

<div class="question"><div class="q-num advanced">84</div><div class="q-body advanced">現在のユーザーが属するグループを確認せよ。</div></div>
<div class="question"><div class="q-num advanced">85</div><div class="q-body advanced"><code>sudo</code> を使って root 権限で <code>/etc/hosts</code> の内容を表示せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 11</div>
    <div class="chapter-title">ログ集計・運用調査</div>
  </div>
  <div class="chapter-commands">awk / find / uptime / crontab</div>
</div>

<div class="question"><div class="q-num advanced">86</div><div class="q-body advanced"><code>access.log</code> の各IPアドレスごとのアクセス数を多い順に集計せよ。</div></div>
<div class="question"><div class="q-num advanced">87</div><div class="q-body advanced"><code>/etc/cron.d/</code> 配下のファイルを確認し、定期実行されているジョブを把握せよ。</div></div>
<div class="question"><div class="q-num advanced">88</div><div class="q-body advanced">サーバーの稼働時間と現在の負荷状況を確認せよ。</div></div>
<div class="question"><div class="q-num advanced">89</div><div class="q-body advanced">特定ユーザー（例：<code>user1</code>）が所有するファイルを <code>/home</code> 配下から検索せよ。</div></div>
</div>

<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">Chapter 12</div>
    <div class="chapter-title">実務想定問題</div>
  </div>
  <div class="chapter-commands">複数コマンドの組み合わせ</div>
</div>

<div class="question"><div class="q-num advanced">90</div><div class="q-body advanced"><code>/var/log/nginx/access.log</code> から HTTP 500系エラーのアクセスを抽出せよ。</div></div>
<div class="question"><div class="q-num advanced">91</div><div class="q-body advanced">ディスク使用率が高い原因を調査し、最も容量を使っているディレクトリを特定せよ。</div></div>
<div class="question"><div class="q-num advanced">92</div><div class="q-body advanced">カレントディレクトリにある全ての <code>.log</code> ファイルを <code>/tmp/</code> へコピーせよ。</div></div>
<div class="question"><div class="q-num advanced">93</div><div class="q-body advanced"><code>/etc/passwd</code> の各ユーザーが使用するデフォルトシェルを一覧で表示せよ。</div></div>
<div class="question"><div class="q-num advanced">94</div><div class="q-body advanced"><code>access.log</code> から特定のIPアドレス（例：<code>192.168.1.100</code>）のアクセスのみ抽出せよ。</div></div>
<div class="question"><div class="q-num advanced">95</div><div class="q-body advanced"><code>/var/log/syslog</code> からエラーログの件数を日付ごとに集計せよ。</div></div>
<div class="question"><div class="q-num advanced">96</div><div class="q-body advanced">現在のシステムのホスト名を確認せよ。</div></div>
<div class="question"><div class="q-num advanced">97</div><div class="q-body advanced">OSのバージョン情報を確認せよ。</div></div>
<div class="question"><div class="q-num advanced">98</div><div class="q-body advanced"><code>curl</code> でREST APIからJSONを取得し、特定のキーの値だけを抽出せよ。<br>（例：レスポンスの <code>status</code> フィールドだけを取り出す）</div></div>
<div class="question"><div class="q-num advanced">99</div><div class="q-body advanced"><code>/var/log/auth.log</code> から、SSHログイン成功ログを確認せよ。</div></div>
<div class="question"><div class="q-num advanced">100</div><div class="q-body advanced">Webサーバーにアクセスできないという報告を受けた。以下の3ステップで障害調査を行え。<br>① サービスの状態確認 → ② ポートのLISTEN確認 → ③ アクセスログのエラー確認</div></div>
</div>

</div>

<!-- 導線ページ -->
<div class="footer-note">
  <h2>お疲れ様でした！</h2>
  <p>100問すべてに取り組んだあなたは、<br>Linuxの基礎から実務まで幅広くカバーしました。</p>
  <p style="margin-top:16px;">コマンドは繰り返しが大事です。<br>3周することを目標に、ぜひ続けてください。</p>
  <div class="courses">
    <p style="font-weight:700; margin-bottom:12px;">もっと実践的に学びたい方へ ―「Linuxマスター」</p>
    <ul>
      <li>Linux 入門編</li>
      <li>Linux 中級編</li>
      <li>Linux 上級編</li>
    </ul>
  </div>
  <p>現場で使えるスキルを順番に身につけたい方は、<br>こちらもチェックしてください。</p>
  <div class="link">詳細はこちら：https://note.com/reo_engineer_/m/mcfb197ddfea7</div>
</div>

</body>
</html>
"""

def make_answers_html():
    return """<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<title>Linux 100 Knocks — 解答集</title>
""" + CSS + """
<style>
  code { font-family: "SF Mono","Menlo","Monaco","Courier New",monospace; background:#f0f0f0; padding:1px 4px; border-radius:3px; font-size:0.9em; }
</style>
</head>
<body>

<!-- 表紙 -->
<div class="cover">
  <div class="cover-badge">Answer Book</div>
  <h1>Linux<br><span>100 Knocks</span></h1>
  <div class="cover-divider"></div>
  <div class="subtitle">未経験から実務レベルへ進む<br>Linuxコマンド練習帳</div>
  <div class="cover-meta">解答集 — Answers Edition（コマンド＋解説付き）</div>
</div>

<!-- 目次 -->
<div class="toc">
  <h2>目次</h2>
  <table>
    <tr><td>第1章</td><td>基本操作</td><td>Q1〜10</td></tr>
    <tr><td>第2章</td><td>ファイル・ディレクトリ操作</td><td>Q11〜25</td></tr>
    <tr><td>第3章</td><td>システム情報確認</td><td>Q26〜30</td></tr>
    <tr><td>第4章</td><td>テキスト検索・加工</td><td>Q31〜45</td></tr>
    <tr><td>第5章</td><td>ファイル検索・権限管理</td><td>Q46〜56</td></tr>
    <tr><td>第6章</td><td>プロセス管理</td><td>Q57〜64</td></tr>
    <tr><td>第7章</td><td>ネットワーク確認</td><td>Q65〜70</td></tr>
    <tr><td>第8章</td><td>圧縮・アーカイブ・容量確認</td><td>Q71〜78</td></tr>
    <tr><td>第9章</td><td>ログ・ネットワーク調査</td><td>Q79〜83</td></tr>
    <tr><td>第10章</td><td>ユーザー・グループ</td><td>Q84〜85</td></tr>
    <tr><td>第11章</td><td>ログ集計・運用調査</td><td>Q86〜89</td></tr>
    <tr><td>第12章</td><td>実務想定問題</td><td>Q90〜100</td></tr>
  </table>
</div>

<div class="content">

""" + generate_answers_body() + """

</div>

<!-- 導線ページ -->
<div class="footer-note">
  <h2>全100問、お疲れ様でした！</h2>
  <p>コマンドは「知っている」だけでは不十分です。<br>実際に手を動かして反復練習することで、<br>体に染み付いていきます。</p>
  <div class="courses">
    <p style="font-weight:700; margin-bottom:12px;">ステップアップしたい方へ ―「Linuxマスター」</p>
    <ul>
      <li>Linux 入門編</li>
      <li>Linux 中級編</li>
      <li>Linux 上級編</li>
    </ul>
  </div>
  <p>現場で使えるスキルを順番に身につけたい方は、<br>こちらもチェックしてください。</p>
  <div class="link">詳細はこちら：https://note.com/reo_engineer_/m/mcfb197ddfea7</div>
</div>

</body>
</html>
"""

def generate_answers_body():
    answers = [
        # (num, question, code, explanation, level)
        (1, "現在いるディレクトリのパスを表示せよ。",
         "pwd",
         "<code>pwd</code> は &quot;print working directory&quot; の略。ターミナルを開いたとき「今どこにいるか」を確認する最初のコマンドです。",
         "beginner"),
        (2, "ホームディレクトリへ移動せよ。",
         "cd ~\n# または\ncd",
         "<code>~</code> はホームディレクトリ（例：<code>/home/username</code>）を表す記号です。<code>cd</code> だけでも同じ動作をします。",
         "beginner"),
        (3, "カレントディレクトリのファイルとディレクトリの一覧を表示せよ。",
         "ls",
         "<code>ls</code> は &quot;list&quot; の略。ファイルとディレクトリを一覧で表示します。",
         "beginner"),
        (4, "隠しファイル（. で始まるファイル）を含めて一覧を表示せよ。",
         "ls -a",
         "<code>-a</code> は &quot;all&quot; の略。<code>.bashrc</code> や <code>.ssh/</code> のような隠しファイルも表示されます。",
         "beginner"),
        (5, "権限・所有者・サイズ・更新日時を含む詳細な一覧を表示せよ。",
         "ls -l",
         "<code>-l</code> は &quot;long format&quot; の略。権限・所有者・グループ・サイズ・更新日時が表示されます。",
         "beginner"),
        (6, "隠しファイルを含めた詳細一覧を表示せよ。",
         "ls -la\n# または\nls -al",
         "オプションは組み合わせて使えます。<code>-l</code> と <code>-a</code> を同時に指定することで隠しファイルも含めた詳細一覧が表示されます。",
         "beginner"),
        (7, "画面の表示をクリアせよ。",
         "clear",
         "画面の出力が多くなったときに使います。<code>Ctrl + L</code> のショートカットでも同じ効果があります。",
         "beginner"),
        (8, "過去に実行したコマンドの履歴を表示せよ。",
         "history",
         "過去に実行したコマンドが番号付きで表示されます。<code>!123</code> のように番号を指定して再実行できます。<code>Ctrl + R</code> で履歴を検索できます。",
         "beginner"),
        (9, "ターミナルに Hello, Linux! と表示せよ。",
         'echo "Hello, Linux!"',
         "<code>echo</code> は文字列を出力するコマンドです。スクリプト内でのメッセージ表示や変数の内容確認によく使います。",
         "beginner"),
        (10, "ls コマンドのマニュアル（使い方）を表示せよ。",
         "man ls",
         "<code>man</code> は &quot;manual&quot; の略。コマンドの使い方・オプション・使用例を詳しく確認できます。<code>q</code> で終了します。",
         "beginner"),
        (11, "test.txt という名前の空のファイルを作成せよ。",
         "touch test.txt",
         "<code>touch</code> は本来タイムスタンプを更新するコマンドですが、存在しないファイル名を指定すると空のファイルを作成します。",
         "beginner"),
        (12, "mydir という名前のディレクトリを作成せよ。",
         "mkdir mydir",
         "<code>mkdir</code> は &quot;make directory&quot; の略です。",
         "beginner"),
        (13, "test.txt を backup.txt という名前でコピーせよ。",
         "cp test.txt backup.txt",
         "<code>cp &lt;コピー元&gt; &lt;コピー先&gt;</code> の形式で使います。",
         "beginner"),
        (14, "backup.txt を mydir/ ディレクトリの中へ移動せよ。",
         "mv backup.txt mydir/",
         "<code>mv</code> は &quot;move&quot; の略。<code>mv &lt;移動元&gt; &lt;移動先&gt;</code> の形式で使います。",
         "beginner"),
        (15, "test.txt を renamed.txt にリネームせよ。",
         "mv test.txt renamed.txt",
         "移動先に別のファイル名を指定することで、リネームと同じ効果が得られます。",
         "beginner"),
        (16, "renamed.txt を削除せよ。",
         "rm renamed.txt",
         "<code>rm</code> は &quot;remove&quot; の略。削除したファイルはゴミ箱に入らず、即座に削除されます。注意して使いましょう。",
         "beginner"),
        (17, "mydir/ ディレクトリをその中身ごと削除せよ。",
         "rm -r mydir/",
         "<code>-r</code> は &quot;recursive&quot;（再帰的）の略で、ディレクトリの中身ごと削除します。誤って重要なディレクトリを削除しないよう注意してください。",
         "beginner"),
        (18, "/etc/hostname の内容を表示せよ。",
         "cat /etc/hostname",
         "<code>cat</code> は &quot;concatenate&quot; の略で、ファイルの内容を画面に出力します。<code>/etc/hostname</code> にはサーバーのホスト名が記載されています。",
         "beginner"),
        (19, "/etc/hosts の内容を行番号付きで表示せよ。",
         "cat -n /etc/hosts",
         "<code>-n</code> オプションで行番号を付けて表示できます。<code>/etc/hosts</code> はIPアドレスとホスト名の対応表です。",
         "beginner"),
        (20, "/var/log/syslog の先頭10行を表示せよ。",
         "head /var/log/syslog",
         "<code>head</code> はデフォルトで先頭10行を表示します。大きなログファイルの内容を手早く確認するときに使います。",
         "beginner"),
        (21, "/var/log/syslog の末尾10行を表示せよ。",
         "tail /var/log/syslog",
         "<code>tail</code> はデフォルトで末尾10行を表示します。最新のログを確認するときによく使います。",
         "beginner"),
        (22, "/var/log/syslog の行数を数えよ。",
         "wc -l /var/log/syslog",
         "<code>wc</code> は &quot;word count&quot; の略で、<code>-l</code> オプションで行数のみを表示します。",
         "beginner"),
        (23, "/var/log/syslog から error を含む行を検索せよ。",
         'grep "error" /var/log/syslog',
         "<code>grep</code> は指定した文字列を含む行を抽出します。ログ調査の基本中の基本です。",
         "beginner"),
        (24, "/etc/passwd からユーザー名のみ（コロン区切りの1フィールド目）を抽出せよ。",
         "cut -d: -f1 /etc/passwd",
         "<code>cut</code> は区切り文字でフィールドを分割して特定フィールドを抽出します。<code>-d:</code> でコロンを区切り文字に指定し、<code>-f1</code> で1フィールド目を取得します。",
         "beginner"),
        (25, "test.sh に実行権限を付与せよ。",
         "chmod +x test.sh",
         "<code>chmod</code> は &quot;change mode&quot; の略で、ファイルの権限を変更します。<code>+x</code> は実行権限（execute）を付与するという意味です。",
         "beginner"),
        (26, "現在ログイン中のユーザー名を表示せよ。",
         "whoami",
         "&quot;Who am I?&quot; の略。<code>sudo</code> などで権限を切り替えたあと、今どのユーザーで動作しているかを確認するときに使います。",
         "beginner"),
        (27, "現在のユーザーのUID・GID・グループ情報を表示せよ。",
         "id",
         "UID・GID・所属するグループが一覧で表示されます。<code>sudo</code> できるかの確認（sudo グループに属しているか）にも使います。",
         "beginner"),
        (28, "ディスクの空き容量を人間が読みやすい形式（GB/MB表示）で表示せよ。",
         "df -h",
         "<code>df</code> は &quot;disk free&quot; の略で、<code>-h</code> は &quot;human-readable&quot; の略です。<code>/</code> がほぼ100%になっていたらディスクフル障害が疑われます。",
         "beginner"),
        (29, "カレントディレクトリのディスク使用量を表示せよ。",
         "du -sh .",
         "<code>du</code> は &quot;disk usage&quot; の略です。<code>-s</code> は合計値のみ表示、<code>-h</code> は人間が読みやすい単位で表示します。",
         "beginner"),
        (30, "空きメモリを人間が読みやすい形式（MB/GB表示）で表示せよ。",
         "free -h",
         "メモリの使用量・空き容量・バッファ・キャッシュを確認できます。<code>-h</code> で GB/MB 単位で表示されます。",
         "beginner"),
        (31, "/var/log/syslog の先頭20行を表示せよ。",
         "head -n 20 /var/log/syslog",
         "<code>head -n &lt;行数&gt;</code> で表示行数を指定できます。",
         "intermediate"),
        (32, "/var/log/syslog の末尾50行を表示せよ。",
         "tail -n 50 /var/log/syslog",
         "<code>tail -n &lt;行数&gt;</code> で末尾から表示する行数を指定できます。",
         "intermediate"),
        (33, "/var/log/syslog をページ送りで閲覧せよ（q で終了できる）。",
         "less /var/log/syslog",
         "<code>less</code> は大きなファイルをページ単位で閲覧するコマンドです。スペースで次ページ、<code>b</code> で前ページ、<code>/キーワード</code> で検索、<code>q</code> で終了します。",
         "intermediate"),
        (34, "/var/log/syslog の行数・単語数・バイト数をまとめて表示せよ。",
         "wc /var/log/syslog",
         "<code>wc</code> は行数・単語数・バイト数を順に表示します。ファイルのサイズ感を把握するときに使います。",
         "intermediate"),
        (35, "/var/log/syslog をリアルタイムで監視せよ（更新されるたびに末尾が表示される）。",
         "tail -f /var/log/syslog",
         "<code>-f</code> は &quot;follow&quot;（追跡）の略で、ファイルに書き込まれるたびにリアルタイムで表示されます。障害調査や動作確認中のログ監視に欠かせないコマンドです。<code>Ctrl + C</code> で終了します。",
         "intermediate"),
        (36, "/var/log/syslog から ERROR を大文字・小文字を区別せずに検索せよ。",
         'grep -i "error" /var/log/syslog',
         "<code>-i</code> は &quot;ignore case&quot;（大文字小文字を無視）の略です。<code>error</code>・<code>Error</code>・<code>ERROR</code> など表記ゆれがある場合に便利です。",
         "intermediate"),
        (37, "/var/log/syslog から error を含まない行を表示せよ。",
         'grep -v "error" /var/log/syslog',
         "<code>-v</code> は &quot;invert match&quot;（マッチしない行を表示）の略です。不要な行を除外するときに使います。",
         "intermediate"),
        (38, "/var/log/syslog で error にマッチする行の行番号を合わせて表示せよ。",
         'grep -n "error" /var/log/syslog',
         "<code>-n</code> は &quot;line number&quot;（行番号）の略です。エラー箇所を特定したあと、エディタで該当行へジャンプするときに使います。",
         "intermediate"),
        (39, "/var/log/syslog に error が何行あるかを数えよ。",
         'grep -c "error" /var/log/syslog',
         "<code>-c</code> は &quot;count&quot;（カウント）の略で、マッチした行数のみを返します。",
         "intermediate"),
        (40, "/etc/passwd の行を辞書順にソートして表示せよ。",
         "sort /etc/passwd",
         "<code>sort</code> はファイルの行を辞書順（アルファベット順）に並べ替えます。",
         "intermediate"),
        (41, "data.txt から重複している行を除いて表示せよ。",
         "sort data.txt | uniq",
         "<code>uniq</code> は連続した重複行を除去するコマンドです。<code>sort</code> で並べ替えてから使うと、離れた場所にある重複行も除去できます。",
         "intermediate"),
        (42, "access.log の1フィールド目（スペース区切り）を全行分表示せよ。",
         "awk '{print $1}' access.log",
         "<code>awk</code> はテキスト処理の強力なツールです。<code>$1</code> は1フィールド目を表します。デフォルトの区切り文字はスペースです。",
         "intermediate"),
        (43, "access.log から重複を除いたIPアドレスの一覧を表示せよ。",
         "awk '{print $1}' access.log | sort | uniq",
         "<code>awk</code> でIPアドレスを抽出し、<code>sort</code> で並べ替え、<code>uniq</code> で重複を除去するパイプ処理です。コマンドを組み合わせるパイプ（<code>|</code>）は実務で頻繁に使います。",
         "intermediate"),
        (44, "/var/log/syslog の error という文字列を ERROR に置換して表示せよ。",
         "sed 's/error/ERROR/g' /var/log/syslog",
         "<code>sed</code> は &quot;stream editor&quot; の略です。<code>s/置換前/置換後/g</code> の形式で文字列を置換します。<code>g</code> フラグで行内の全てを置換します。",
         "intermediate"),
        (45, "あるファイルから空行を削除して表示せよ。",
         "sed '/^$/d' filename",
         "<code>^$</code> は「行頭から行末まで何もない」つまり空行を表す正規表現です。<code>d</code> は削除（delete）を意味します。",
         "intermediate"),
        (46, "親ディレクトリを含めて logs/2024/01 というディレクトリ階層を一度に作成せよ。",
         "mkdir -p logs/2024/01",
         "<code>-p</code> は &quot;parents&quot;（親ディレクトリ）の略で、途中のディレクトリが存在しなくても一括作成します。",
         "intermediate"),
        (47, "/home 配下にある .txt ファイルを全て検索せよ。",
         'find /home -name "*.txt"',
         "<code>find</code> はディレクトリを再帰的に検索します。<code>-name</code> はファイル名パターンを指定します。<code>*</code> はワイルドカードです。",
         "intermediate"),
        (48, "/var/log 配下でサイズが1MB以上のファイルを検索せよ。",
         "find /var/log -size +1M",
         "<code>-size +1M</code> は「1MB より大きい」を意味します。<code>+</code> は「以上」、<code>-</code> は「以下」です。ディスク不足の原因調査に使います。",
         "intermediate"),
        (49, "カレントディレクトリ以下で7日以内に更新されたファイルを検索せよ。",
         "find . -mtime -7",
         "<code>-mtime -7</code> は「変更日時が7日以内」を意味します。最近変更されたファイルを探すときに使います。",
         "intermediate"),
        (50, "test.txt へのシンボリックリンク link.txt を作成せよ。",
         "ln -s test.txt link.txt",
         "シンボリックリンクはWindowsのショートカットに相当します。<code>-s</code> がないとハードリンクになります。",
         "intermediate"),
        (51, "test.txt のパーミッションを 644（オーナーのみ書き込み可）に設定せよ。",
         "chmod 644 test.txt",
         "<code>644</code> は「オーナーのみ書き込め、他は読むだけ」という設定で、設定ファイルによく使われます。",
         "intermediate"),
        (52, "mydir/ ディレクトリとその配下すべてのパーミッションを 755 に設定せよ。",
         "chmod -R 755 mydir/",
         "<code>-R</code> は &quot;recursive&quot;（再帰的）で、ディレクトリ配下にも一括適用します。<code>755</code> はWebサーバーのドキュメントルートによく使われます。",
         "intermediate"),
        (53, "test.txt の所有者を user1 に変更せよ。",
         "chown user1 test.txt",
         "<code>chown</code> は &quot;change owner&quot; の略です。<code>sudo</code> が必要な場合があります。",
         "intermediate"),
        (54, "test.txt の所有者を user1、グループを group1 に変更せよ。",
         "chown user1:group1 test.txt",
         "<code>ユーザー名:グループ名</code> の形式で所有者とグループを同時に変更できます。",
         "intermediate"),
        (55, "現在の umask 値を確認せよ。",
         "umask",
         "<code>umask</code> は新規作成ファイルのデフォルト権限を制御します。一般的な値は <code>022</code>（新規ファイルが <code>644</code>、ディレクトリが <code>755</code> になる設定）です。",
         "intermediate"),
        (56, "umask を 022 に設定せよ。",
         "umask 022",
         "この設定では新規作成ファイルのパーミッションが <code>644</code>（<code>666 - 022</code>）、ディレクトリが <code>755</code>（<code>777 - 022</code>）になります。",
         "intermediate"),
        (57, "現在実行中の全プロセスを詳細表示せよ。",
         "ps aux",
         "<code>a</code>=全ユーザー、<code>u</code>=詳細表示、<code>x</code>=端末なしのプロセスも表示します。CPU使用率・メモリ使用率・PIDなどが確認できます。",
         "intermediate"),
        (58, "nginx という名前のプロセスを検索せよ。",
         "ps aux | grep nginx",
         "<code>ps aux</code> の出力を <code>grep</code> でフィルタリングします。サービスが動いているか確認するときに使います。",
         "intermediate"),
        (59, "リアルタイムでプロセスの状態・CPU・メモリ使用率を確認せよ。",
         "top",
         "CPU・メモリ使用率の高いプロセスをリアルタイムで確認できます。<code>q</code> で終了、<code>1</code> でCPUコアごとの使用率を表示できます。",
         "intermediate"),
        (60, "PID が 1234 のプロセスを終了（シグナル TERM を送る）せよ。",
         "kill 1234",
         "<code>kill</code> はデフォルトで SIGTERM（正常終了リクエスト）を送ります。プロセスに後処理の機会を与えます。",
         "intermediate"),
        (61, "PID が 1234 のプロセスを強制終了（シグナル KILL を送る）せよ。",
         "kill -9 1234",
         "<code>-9</code> は SIGKILL（強制終了）を意味します。通常の <code>kill</code> で終了しない場合に使いますが、データが失われる可能性があります。最終手段として使ってください。",
         "intermediate"),
        (62, "nginx という名前のプロセスをすべて終了せよ。",
         "pkill nginx",
         "<code>pkill</code> はプロセス名でまとめて終了できます。PIDを調べる手間が省けます。",
         "intermediate"),
        (63, "バックグラウンドで sleep 60 を実行し、ジョブ番号を確認せよ。",
         "sleep 60 &\njobs",
         "コマンドの末尾に <code>&amp;</code> を付けるとバックグラウンドで実行されます。<code>jobs</code> でバックグラウンドジョブの一覧と番号が確認できます。",
         "intermediate"),
        (64, "バックグラウンドで動いているジョブをフォアグラウンドに戻せ。",
         "fg\n# ジョブが複数ある場合は番号を指定\nfg %1",
         "<code>fg</code> は &quot;foreground&quot; の略で、バックグラウンドのジョブをフォアグラウンドに戻します。<code>Ctrl + Z</code> でフォアグラウンドのジョブをバックグラウンドに送ることもできます。",
         "intermediate"),
        (65, "NICの一覧とそれぞれのIPアドレスを確認せよ。",
         "ip addr\n# または短縮形\nip a",
         "<code>ip addr</code> はネットワークインターフェース（NIC）とIPアドレスを表示します。<code>inet</code> がIPv4、<code>inet6</code> がIPv6です。",
         "intermediate"),
        (66, "デフォルトゲートウェイを確認せよ。",
         "ip route\n# または短縮形\nip r",
         "ルーティングテーブルが表示されます。<code>default via &lt;IPアドレス&gt;</code> がデフォルトゲートウェイです。",
         "intermediate"),
        (67, "google.com に3回だけ疎通確認（ping）を送れ。",
         "ping -c 3 google.com",
         "<code>-c</code> は &quot;count&quot;（回数）の略で、指定した回数だけ ping を送って自動終了します。指定しないと無限に送り続けます（<code>Ctrl + C</code> で停止）。",
         "intermediate"),
        (68, "https://example.com のHTTPレスポンスボディを取得せよ。",
         "curl https://example.com",
         "<code>curl</code> はURLからデータを取得するコマンドです。WebサーバーやAPIの疎通確認、ヘルスチェックによく使います。",
         "intermediate"),
        (69, "curl でHTTPステータスコードだけを取得せよ。",
         'curl -o /dev/null -w "%{http_code}" https://example.com',
         "<code>-o /dev/null</code> でレスポンスボディを捨て、<code>-w &quot;%{http_code}&quot;</code> でステータスコードのみ表示します。<code>200</code> なら正常、<code>500</code> ならサーバーエラーです。",
         "intermediate"),
        (70, "現在LISTENしているポートとプロセス名を一覧表示せよ。",
         "ss -tulnp",
         "<code>t</code>=TCP、<code>u</code>=UDP、<code>l</code>=LISTEN中のみ、<code>n</code>=数字で表示、<code>p</code>=プロセス名も表示します。",
         "intermediate"),
        (71, "mydir/ ディレクトリを mydir.tar.gz に圧縮せよ。",
         "tar -czvf mydir.tar.gz mydir/",
         "<code>c</code>=作成、<code>z</code>=gzip圧縮、<code>v</code>=処理ファイルを表示、<code>f</code>=ファイル名指定です。バックアップや転送でよく使います。",
         "advanced"),
        (72, "mydir.tar.gz を解凍せよ。",
         "tar -xzvf mydir.tar.gz",
         "<code>x</code>=展開（extract）、<code>z</code>=gzip解凍、<code>v</code>=表示、<code>f</code>=ファイル指定です。<code>x</code> が <code>c</code> に変わるだけで覚えやすいです。",
         "advanced"),
        (73, "mydir.tar.gz の中身を解凍せずに確認せよ。",
         "tar -tzvf mydir.tar.gz",
         "<code>t</code> は &quot;list&quot;（一覧表示）の意味で、解凍せずに中身を確認できます。展開前に中身を確認する習慣をつけましょう。",
         "advanced"),
        (74, "test.txt を gzip で圧縮せよ。",
         "gzip test.txt",
         "圧縮すると <code>test.txt.gz</code> というファイルが作られ、元のファイルは消えます。元ファイルを残したい場合は <code>gzip -k test.txt</code>（keep）を使います。",
         "advanced"),
        (75, "test.txt.gz を解凍せよ。",
         "gzip -d test.txt.gz\n# または\ngunzip test.txt.gz",
         "<code>-d</code> は &quot;decompress&quot;（解凍）の略です。<code>gunzip</code> は <code>gzip -d</code> のエイリアスです。",
         "advanced"),
        (76, "mydir/ を mydir.zip に圧縮せよ。",
         "zip -r mydir.zip mydir/",
         "<code>-r</code> は &quot;recursive&quot;（再帰的）でディレクトリ内も含めて圧縮します。Windows環境と共有するファイルは zip 形式がよく使われます。",
         "advanced"),
        (77, "/var/log 配下の各ディレクトリの容量を一覧表示せよ。",
         "du -sh /var/log/*",
         "<code>-s</code> は合計のみ、<code>-h</code> は人間が読みやすい形式です。<code>*</code> でディレクトリ内の全てを対象にします。",
         "advanced"),
        (78, "/var/log 配下で最も容量の大きいファイルを探せ。",
         "du -sh /var/log/* | sort -rh | head -n 10",
         "<code>sort -rh</code> は人間が読みやすい形式のサイズで逆順（大きい順）にソートします。ディスクフル時の原因特定に使います。",
         "advanced"),
        (79, "systemdのジャーナルログの最新100行を確認せよ。",
         "journalctl -n 100",
         "<code>journalctl</code> は systemd のジャーナルログを確認するコマンドです。<code>-n &lt;行数&gt;</code> で末尾から表示する行数を指定できます。<code>-f</code> でリアルタイム監視もできます。",
         "advanced"),
        (80, "nginx サービスのログのみを確認せよ。",
         "journalctl -u nginx",
         "<code>-u &lt;サービス名&gt;</code> で特定のサービスのログだけを絞り込めます。<code>--since &quot;1 hour ago&quot;</code> のように期間も指定できます。",
         "advanced"),
        (81, "80番ポートでLISTENしているプロセスを特定せよ。",
         "ss -tulnp | grep :80",
         "<code>ss</code> の出力を <code>grep :80</code> でフィルタリングします。Webサーバーが起動しているか確認するときに使います。",
         "advanced"),
        (82, "/var/log/auth.log からSSHログイン失敗のログを抽出せよ。",
         'grep "Failed password" /var/log/auth.log',
         "<code>auth.log</code> には認証ログが記録されています。不正アクセスの調査やセキュリティ確認に使います。",
         "advanced"),
        (83, "google.com の名前解決結果を確認せよ。",
         "dig google.com\n# または\nnslookup google.com",
         "<code>dig</code> はDNSのクエリ詳細が確認でき、<code>nslookup</code> はよりシンプルな出力です。名前解決の問題調査に使います。",
         "advanced"),
        (84, "現在のユーザーが属するグループを確認せよ。",
         "groups",
         "所属するグループ名の一覧が表示されます。<code>sudo</code> グループに属していれば管理者権限が使えます。",
         "advanced"),
        (85, "sudo を使って root 権限で /etc/hosts の内容を表示せよ。",
         "sudo cat /etc/hosts",
         "<code>sudo</code> は &quot;superuser do&quot; の略で、コマンドの前に付けることで root 権限で実行できます。パスワードを聞かれた場合は自分のユーザーパスワードを入力します。",
         "advanced"),
        (86, "access.log の各IPアドレスごとのアクセス数を多い順に集計せよ。",
         "awk '{print $1}' access.log | sort | uniq -c | sort -rn",
         "<code>uniq -c</code> はユニークな行をカウントします。<code>sort -rn</code> は数値で逆順にソートします。アクセス解析や不正アクセスの調査によく使います。",
         "advanced"),
        (87, "/etc/cron.d/ 配下のファイルを確認し、定期実行されているジョブを把握せよ。",
         "ls -la /etc/cron.d/\ncat /etc/cron.d/*",
         "<code>/etc/cron.d/</code> には定期実行タスクの設定ファイルが格納されています。crontab の書式（分・時・日・月・曜日 ユーザー コマンド）で記述されています。",
         "advanced"),
        (88, "サーバーの稼働時間と現在の負荷状況を確認せよ。",
         "uptime",
         "現在時刻・稼働時間（uptime）・ログインユーザー数・ロードアベレージが表示されます。ロードアベレージはCPUコア数と比較します（1コアで1.0以上は高負荷）。",
         "advanced"),
        (89, "特定ユーザー（例：user1）が所有するファイルを /home 配下から検索せよ。",
         "find /home -user user1",
         "<code>-user &lt;ユーザー名&gt;</code> で特定ユーザーが所有するファイルを絞り込めます。ユーザーが削除された後の残留ファイルを探すときにも使います。",
         "advanced"),
        (90, "/var/log/nginx/access.log から HTTP 500系エラーのアクセスを抽出せよ。",
         'grep " 5[0-9][0-9] " /var/log/nginx/access.log',
         "<code>5[0-9][0-9]</code> は 500〜599 にマッチする正規表現です。スペースで囲むことで他の数字との誤マッチを防ぎます。500系はサーバー側エラーを示します。",
         "advanced"),
        (91, "ディスク使用率が高い原因を調査し、最も容量を使っているディレクトリを特定せよ。",
         "df -h\ndu -sh /var/* | sort -rh | head -n 10",
         "まず <code>df -h</code> でどのパーティションが逼迫しているかを確認し、次に <code>du</code> でそのディレクトリ内の容量をトップ10表示します。<code>/var/log</code> が原因のことが多いです。",
         "advanced"),
        (92, "カレントディレクトリにある全ての .log ファイルを /tmp/ へコピーせよ。",
         "cp *.log /tmp/",
         "<code>*.log</code> はワイルドカードで、拡張子が <code>.log</code> のファイル全てにマッチします。ログのバックアップや別サーバーへの転送前の準備に使います。",
         "advanced"),
        (93, "/etc/passwd の各ユーザーが使用するデフォルトシェルを一覧で表示せよ。",
         "cut -d: -f1,7 /etc/passwd",
         "<code>/etc/passwd</code> の1フィールド目はユーザー名、7フィールド目はデフォルトシェルです。<code>/bin/bash</code>、<code>/bin/sh</code>、<code>/usr/sbin/nologin</code> などが表示されます。",
         "advanced"),
        (94, "access.log から特定のIPアドレス（例：192.168.1.100）のアクセスのみ抽出せよ。",
         'grep "^192.168.1.100 " access.log',
         "<code>^</code> は行頭を意味します。IPアドレスの後ろにスペースを付けることで、前方一致による誤マッチを防ぎます。",
         "advanced"),
        (95, "/var/log/syslog からエラーログの件数を日付ごとに集計せよ。",
         'grep -i "error" /var/log/syslog | awk \'{print $1, $2}\' | sort | uniq -c',
         "ログの先頭に日付（<code>Jun 7 12:34:56</code> 形式）がある場合、月と日を取り出して集計します。<code>uniq -c</code> で件数カウントします。",
         "advanced"),
        (96, "現在のシステムのホスト名を確認せよ。",
         "hostname\n# または\ncat /etc/hostname",
         "<code>hostname</code> コマンドはシステムのホスト名を表示します。複数のサーバーで作業するときに「今どのサーバーにいるか」の確認に使います。",
         "advanced"),
        (97, "OSのバージョン情報を確認せよ。",
         "cat /etc/os-release\n# または\nlsb_release -a",
         "<code>/etc/os-release</code> はほぼ全てのLinuxディストリビューションで使えます。OS名・バージョン・コードネームなどが確認できます。",
         "advanced"),
        (98, "curl でREST APIからJSONを取得し、特定のキーの値だけを抽出せよ。",
         "curl -s https://api.example.com/data | grep -o '&quot;status&quot;:&quot;[^&quot;]*&quot;'\n# jq がある場合（より正確）\ncurl -s https://api.example.com/data | jq '.status'",
         "<code>-s</code> は &quot;silent&quot;（進捗表示なし）の略です。<code>jq</code> はJSONを扱うための専用コマンドで、<code>apt install jq</code> でインストールできます。",
         "advanced"),
        (99, "/var/log/auth.log から、SSHログイン成功ログを確認せよ。",
         'grep "Accepted password\\|Accepted publickey" /var/log/auth.log | tail -n 50',
         "SSHログイン成功のログには &quot;Accepted password&quot; や &quot;Accepted publickey&quot; が含まれます。不審なログイン（時間帯・IPアドレス）がないか確認します。",
         "advanced"),
        (100, "Webサーバーにアクセスできないという報告を受けた。障害調査を3ステップで実施せよ。",
         "# ① サービスの状態確認\nsystemctl status nginx\n\n# ② 80番ポートのLISTEN確認\nss -tulnp | grep :80\n\n# ③ アクセスログのエラー確認\ntail -n 50 /var/log/nginx/access.log\ngrep &quot; 5[0-9][0-9] &quot; /var/log/nginx/access.log | tail -n 20",
         "障害調査は「サービスは起動しているか → ポートは開いているか → ログにエラーはないか」の順で調査します。この3ステップを素早く実行できるかが、現場での対応力を左右します。",
         "advanced"),
    ]

    # Chapter headers
    chapters = {
        1:  ("Chapter 01", "基本操作",              "pwd / cd / ls / clear / history / echo / man"),
        11: ("Chapter 02", "ファイル・ディレクトリ操作", "touch / mkdir / cp / mv / rm / find / ln"),
        26: ("Chapter 03", "システム情報確認",        "whoami / id / df / du / free"),
        31: ("Chapter 04", "テキスト検索・加工",        "grep / sort / uniq / cut / awk / sed / head / tail / less / wc"),
        46: ("Chapter 05", "ファイル検索・権限管理",    "chmod / chown / ls -l / umask / mkdir / find / ln"),
        57: ("Chapter 06", "プロセス管理",             "ps / top / kill / pkill / jobs / fg / bg"),
        65: ("Chapter 07", "ネットワーク確認",          "ip / ping / curl / ss / dig"),
        71: ("Chapter 08", "圧縮・アーカイブ・容量確認",  "tar / gzip / zip / unzip / du"),
        79: ("Chapter 09", "ログ・ネットワーク調査",      "journalctl / ss / grep / dig"),
        84: ("Chapter 10", "ユーザー・グループ",        "whoami / id / groups / sudo"),
        86: ("Chapter 11", "ログ集計・運用調査",        "awk / find / uptime / crontab"),
        90: ("Chapter 12", "実務想定問題",             "複数コマンドの組み合わせ"),
    }

    html_parts = []
    current_chapter = None

    for num, question, code, explanation, level in answers:
        if num in chapters:
            if current_chapter is not None:
                html_parts.append('</div>')
            ch_num, ch_title, ch_cmds = chapters[num]
            html_parts.append(f'''
<div class="chapter">
<div class="chapter-header">
  <div>
    <div class="chapter-num">{ch_num}</div>
    <div class="chapter-title">{ch_title}</div>
  </div>
  <div class="chapter-commands">{ch_cmds}</div>
</div>
''')
            current_chapter = num

        # Format code: comments start with #
        code_lines = code.split('\n')
        formatted_lines = []
        for line in code_lines:
            stripped = line.strip()
            if stripped.startswith('#'):
                formatted_lines.append(f'<span class="comment">{line}</span>')
            else:
                formatted_lines.append(line)
        formatted_code = '\n'.join(formatted_lines)

        html_parts.append(f'''
<div class="answer">
  <div class="answer-header">
    <div class="a-num">{num}</div>
    <div class="a-question-text">{question}</div>
  </div>
  <div class="code-block"><pre>{formatted_code}</pre></div>
  <div class="explanation">{explanation}</div>
</div>
''')

    if current_chapter is not None:
        html_parts.append('</div>')

    return '\n'.join(html_parts)


def generate_pdf(html_content, output_path, tmp_html_path):
    with open(tmp_html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    cmd = [
        CHROME,
        '--headless',
        '--disable-gpu',
        '--no-sandbox',
        '--run-all-compositor-stages-before-draw',
        '--print-to-pdf-no-header',
        f'--print-to-pdf={output_path}',
        f'file://{tmp_html_path}'
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"ERROR: {result.stderr}", file=sys.stderr)
        return False
    return True


if __name__ == '__main__':
    os.makedirs(DOCS_DIR, exist_ok=True)

    tmp_q = os.path.join(DOCS_DIR, '_tmp_questions.html')
    tmp_a = os.path.join(DOCS_DIR, '_tmp_answers.html')
    out_q = os.path.join(DOCS_DIR, 'linux-100-knocks-questions.pdf')
    out_a = os.path.join(DOCS_DIR, 'linux-100-knocks-answers.pdf')

    print("生成中: 問題PDF...")
    ok1 = generate_pdf(QUESTIONS_HTML, out_q, tmp_q)
    print(f"  → {'OK' if ok1 else 'FAILED'}: {out_q}")

    print("生成中: 解答PDF...")
    answers_html = make_answers_html()
    ok2 = generate_pdf(answers_html, out_a, tmp_a)
    print(f"  → {'OK' if ok2 else 'FAILED'}: {out_a}")

    # cleanup temp files
    for f in [tmp_q, tmp_a]:
        if os.path.exists(f):
            os.remove(f)

    if ok1 and ok2:
        print("\nPDF生成完了！")
    else:
        print("\nエラーが発生しました。")
        sys.exit(1)
