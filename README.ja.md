# monTek by Lutarym

[Deutsch](README.md) | [English](README.en.md) | [Français](README.fr.md) | [Español](README.es.md) | **日本語**

monTEK 電動テレビ天井マウント用の Home Assistant 統合です。Tuya クラウドを使わず、ローカルネットワーク経由で直接マウントを操作します（Tuya プロトコル 3.5、TinyTuya）。

## インストール

### HACS を使う場合

1. HACS を開き、右上のメニューから *カスタムリポジトリ*（*Custom repositories*）を選びます
2. URL `https://github.com/Lutarym/monTek-by-Lutarym` を入力し、カテゴリーに *Integration*（統合）を選びます
3. *monTek by Lutarym* を検索してインストールします
4. Home Assistant を再起動します

### 手動の場合

フォルダー `custom_components/montek_tv_mount` を `config` ディレクトリにコピーし、`config/custom_components/montek_tv_mount/manifest.json` というパスになるようにします。その後、Home Assistant を再起動します。

## 設定

1. ルーターでマウントに固定 IP アドレスを割り当てます。
2. 設定 > デバイスとサービス > 統合を追加 > **monTek by Lutarym** を選びます。
3. IP アドレス（*IP address*）、デバイス ID（*Device ID*）、ローカルキー（*Local key*）を入力します。確認のために状態を読み取るだけで、マウントは動きません。

デバイス ID とローカルキーの入手方法は [デバイス ID とローカルキーの調べ方](#デバイス-id-とローカルキーの調べ方) を参照してください。Home Assistant はキーを設定内に保存するため、バックアップにも含まれます。

IP アドレスとローカルキーは、後から「再設定」で変更できます。

## デバイス ID とローカルキーの調べ方

どちらも Tuya の開発者プラットフォームで確認できます。利用は無料で、必要なのは一度だけです。その後、統合はクラウドなしで動作します。Tuya はメニューを変更することがあるため、名称が異なる場合があります（2027 年 1 月時点）。

### 1. アプリでマウントを登録する

マウントは **Smart Life** または **Tuya Smart** アプリに登録されている必要があります。ゲストではなく、正式なアカウントを使ってください。

### 2. 開発者アカウントとプロジェクトを作成する

1. [iot.tuya.com](https://iot.tuya.com/) で登録します。アプリとは別のアカウントで、アプリのログイン情報は使えません。
2. *Cloud* > *Development* > **Create Cloud Project** を選びます。
3. 任意の名前を入力し、*Industry* と *Development Method* の両方で **Smart Home** を選びます。
4. *Data Center* では、アプリのアカウントの地域を選びます。日本の場合、通常は **Western America Data Center** です。Tuya が[全対応国の一覧](https://github.com/tuya/tuya-home-assistant/blob/main/docs/regions_dataCenters.md)を公開しています。
5. 提案された API サービスを確定します。**IoT Core** が含まれている必要があります。

### 3. アプリのアカウントをリンクする

1. プロジェクトの *Devices* タブを開き、**Link Tuya App Account**（または *Link App Account*）> **Add App Account** を選びます。QR コードが表示されます。
2. アプリのプロフィールタブ（*Me*）の右上にあるスキャナーを開き、QR コードを読み取って確認します。
3. 選択を求められた場合は、*Automatic* と *Read Only Status* を選びます。値を読み取るにはこれで十分です。

### 4. デバイス ID をコピーする

*Devices* タブのデバイス一覧にマウントが表示されます。名前は通常「Motorized TV Solution」です。**Device ID** 列の値がデバイス ID です。

### 5. ローカルキーを取得する

1. *Cloud* > **API Explorer** を開き、上部でプロジェクトと同じデータセンターを選びます。
2. *Device Management* の **Query Device Details** を選びます。
3. `device_id` にデバイス ID を入力し、**Submit Request** を押します。
4. 応答の `result` の中に **`local_key`** フィールドがあります。

```json
{
  "result": {
    "id": "YOUR_DEVICE_ID",
    "local_key": "YOUR_LOCAL_KEY"
  },
  "success": true
}
```

引用符を除いた値をコピーします。長さはちょうど 16 文字で、記号が含まれることがあります。

**ローカルキーは秘密にしてください。** キーを知っていて同じネットワークにいる人は、誰でもマウントを操作できます。スクリーンショット、Issue、フォーラムには載せないでください。

### うまくいかないとき

| 問題 | 解決方法 |
|---|---|
| 一覧にデバイスが表示されない | 多くの場合、データセンターが違います。プロジェクトに別のデータセンター（例：*Central Europe*）を追加し、アプリのアカウントをもう一度リンクします。 |
| QR コードを読み取れない | ページを再読み込みします。ブラウザーのダークモード拡張機能をオフにします。 |
| `No permissions` またはサブスクリプションの期限切れ | *IoT Core* の無料トライアルには期限があります。*Cloud* > *Cloud Services* > *IoT Core* で **Extend Trial Period** を申請します。設定済みの統合は、延長しなくても動作し続けます。 |
| 後から統合がキーの誤りを報告する | アプリでマウントを登録し直すと、新しいローカルキーが作られます。手順 5 を繰り返し、新しいキーを Home Assistant に入力します。 |

## 操作ボタン

統合の画面表示はドイツ語と英語に対応しています。ここでは英語のボタン名とその意味を示します。

| ボタン | 意味 | DP | 値 |
|---|---|---|---|
| Up | 上げる | 101 | `move_up` |
| Down | 下げる | 101 | `move_down` |
| Stop | 停止 | 101 | `move_stop` |
| Default position | 標準位置 | 101 | `move_default` |
| Center position | 中央位置 | 103 | `recall_home` |
| Recall position 1–3 | 保存位置 1～3 を呼び出す | 103 | `recall1`–`recall3` |
| Save position 1–3 | 位置 1～3 を保存する | 103 | `mem1`–`mem3` |

**注意：** 「Default position」が機能するかどうかは、モデルによって異なる可能性があります。識別子が `P:PLB-M07 T:2025.06` のマウントでは、このボタンを押しても動きませんでした。ほかのボタンはすべて動作します。

このほかに、エラー 1 とエラー 2（DP 105）を示す診断センサーが 2 つあります。

**メモリーの使い方：** マウントを目的の位置まで動かし、「Stop」を押してから「Save position 1」を押します。確認なしで上書きされます。そのため保存ボタンは自動ダッシュボードには表示されず、デバイスページの「設定」にあります。

## 動作

- 起動、再読み込み、定期取得ではデータを読み取るだけです。コマンドはボタンを押したときにのみ送信されます。
- 「Up」と「Down」は、「Stop」を押すか、マウントが自ら止まるまで動き続けます。
- 移動と保存のコマンドは一度だけ送信されます。確認応答がない場合は、再び動かす代わりにエラーメッセージが表示されます。
- 「Stop」は `cancel` ではなく必ず `move_stop` を送信し、確認応答がなければ最大 3 回送信します。状態の取得に失敗した後もボタンは使えます。ネットワーク接続がないと停止できないため、リモコンを手元に置いてください。
- 状態は 30 秒ごとに読み取られます。マウントに接続できない場合、ほかのボタンは再び応答があるまで利用できません。
- 位置、終端、動作状態は表示されません。現時点でマウントがこれらを報告しないためです。
