# 第6回 解答

## 演習

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：
  [tool call]   glossary_search_glossary({'query': '3レベル'})
- STEP 3 の [tool call]：
  [tool call]   fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
- STEP 4 の [tool call]：
  [tool call]   aws_aws___search_documentation({'search_phrase': 'Amazon S3 バージョニング 概要', 'topics': ['general']})
  [tool call]   aws_aws___search_documentation({'search_phrase': '"Using versioning" "Amazon S3"', 'topics': ['general']})
- 気づき・疑問：
  MCPを利用することで、エージェント側で個別のツールを直接登録しなくても、サーバーからツールの情報を取得して利用できることが分かった。また、設定ファイルを変更するだけで、他の開発者が作ったMCPサーバーを利用できることを確認した。一方で、実際には使用しないツールの説明文もモデルに渡されるため、登録するMCPサーバーが増えると、コンテキストの消費量が増えることにも気づいた。

## 宿題

- 取り組んだレベル：実装

- やったこと：
  既存のload_glossary関数を再利用し、指定された講義回の用語と定義から最大3問のクイズを作成するmake_quiz関数を実装した。また、対応していない講義回が指定された場合には、対応可能な講義回をメッセージとして返すようにした。作成した関数をMCPサーバーに登録した。

- 結果：
  モデルに見えているツールが9個になった。第2回のクイズを作成する質問では、正常に3問のクイズが生成された。

  [tool call]   glossary_make_quiz({'lecture': 2})

  第99回のクイズを作成する質問では、範囲外であることを示すメッセージが返された。

  [tool call]   glossary_make_quiz({'lecture': 99})

  モデルはツールから返された情報をもとに、対応可能な講義回を案内した。

- 気づき・疑問：
  MCPを利用することで、サーバー側にツールを追加するだけで、エージェント側のコードを変更せずに新しい機能を利用できることが分かった。また、ツール側で引数の範囲を確認し、適切なエラーメッセージを返すことで、モデルがその内容を理解し、ユーザーに対応可能な講義回を案内できることを確認した。