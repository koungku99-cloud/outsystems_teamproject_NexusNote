from pathlib import Path
from gtts import gTTS
import os

scenarios = [
    {
        "lang": "ko",
        "texts": [
            "지금부터 이콜트리 인턴십 PMS 팀 프로젝트 주간 진척 상황 및 아키텍처 리뷰 회의를 시작하겠습니다.",
            "회의 시작에 앞서 지난주 배포된 대시보드 테마 전환 기능의 성과를 먼저 공유하겠습니다.",
            "현재 한국어와 영어는 탑다운 및 애자일 레이아웃 적용이 완벽하게 완료되었습니다.",
            "하지만 아랍어 RTL 레이아웃 적용 과정에서 CSS 스타일 충돌과 DOM 미러링 이슈가 여전히 발생하고 있습니다.",
            "이 문제에 대해 김 개발자님, 클래스 기반 스타일링으로 구조를 전면 개선하는 과정에서 예상되는 사이드 이펙트는 무엇인가요?",
            "김 개발자: 네, 구조를 개선하면 기존 CSS 파일의 의존성이 깨질 우려가 있지만, 유지보수 측면에서 장기적으로는 반드시 필요한 작업이라고 생각합니다.",
            "좋습니다. 그러면 레이아웃 정렬 시 마진과 패딩 방향 반전 누락이 없도록 꼼꼼하게 검토해 주시기 바랍니다.",
            "다음 안건은 AI 음성 및 이미지 회의록 자동화 파이프라인 연동 테스트입니다.",
            "Whisper V3와 Gemini 비전 모델을 활용하여 회의록 전사와 요약, 주요 용어 추출까지의 프로세스가 핵심입니다.",
            "오디오 샘플을 통한 STT 변환 정확도를 높이기 위해 잡음 제거 필터와 음성 청크 분할 로직 이식이 필수적입니다.",
            "이 과정에서 API 타임아웃 방지를 위해 대용량 오디오 처리는 반드시 비동기 큐 작업으로 설계해야 합니다.",
            "QA 팀에서는 배포 즉시 다국어 UI 인터페이스 전반에 대한 시나리오 테스트를 시작할 준비를 해주세요.",
            "데이터베이스 엔티티 설계 검토도 진행합니다. 프로젝트, 미팅, 작업 후보, AI 요약, STT 트랜스크립트, 주요 용어 엔티티 간의 관계를 점검합니다.",
            "특히 작업 후보 엔티티와 상태 변경 이력 로그는 데이터 무결성이 매우 중요하므로 트랜잭션 롤백 시나리오를 철저히 점검하세요.",
            "배포 환경 설정 관련해서는, 개인 PC 환경 변수 노출 방지를 위해 .env 파일을 사용하고 깃허브 시크릿 관리를 철저히 합시다.",
            "개발 서버와 스테이징 서버 간의 CORS 설정 및 API 엔드포인트 버전 관리 가이드라인도 공유 문서에 업데이트 부탁드립니다.",
            "사용자 피드백 반영 사항도 점검합니다. 대시보드 로딩 속도 개선을 위해 불필요한 리렌더링을 방지하고 메모이제이션을 적극 도입하세요.",
            "모바일 반응형 레이아웃 깨짐 현상을 방지하기 위해 미디어 쿼리 브레이크포인트를 재정의하고 실기기 테스트도 필수입니다.",
            "마지막으로 각자 맡은 모듈의 유닛 테스트 커버리지를 80퍼센트 이상 달성해 주시기를 바랍니다.",
            "혹시 추가적으로 이번 주 일정이나 기술적인 구현에 있어 어려움이 있는 부분은 없으신가요?",
            "팀원 전체의 의견을 수렴하여 다음 주 스프린트 계획에 반영하도록 하겠습니다.",
            "다국어 지원은 우리 프로젝트의 핵심 경쟁력이므로, 사소한 폰트 깨짐이나 정렬 이슈도 놓치지 맙시다.",
            "특히 아랍어 RTL 환경에서의 텍스트 박스 높이 조정이 생각보다 까다로우니 디자인 팀과 긴밀히 협력하세요.",
            "서버 비용 절감을 위해 불필요한 로그는 비활성화하고 프로덕션 환경에서의 모니터링 체계를 구축합시다.",
            "모든 안건이 논의되었습니다. 오늘 회의는 이것으로 마치고 각자 맡은 업무에 집중해 주시기 바랍니다."
        ],
        "file": "meeting_5min_ko.mp3"
    },
    {
        "lang": "en",
        "texts": [
            "Let's start the weekly progress and architecture review meeting for our EcoTree internship PMS team project.",
            "Before we dive into the agenda, I'd like to share the performance results of the dashboard theme switching feature deployed last week.",
            "Currently, the Top-Down and Agile layouts for Korean and English have been perfectly implemented.",
            "However, we are still experiencing CSS style conflicts and DOM mirroring issues during the Arabic RTL layout application process.",
            "Regarding this issue, Developer Kim, what are the expected side effects when completely refactoring the structure using class-based styling?",
            "Developer Kim: Well, improving the structure might break dependencies in existing CSS files, but I believe it is a necessary task for long-term maintenance.",
            "Sounds good. Please thoroughly check that there are no omissions in reversing margin and padding directions during layout alignment.",
            "The next agenda item is the integration test for the automated AI voice and image meeting minutes pipeline.",
            "The core process involves utilizing Whisper V3 and Gemini vision models for transcription, summarization, and key term extraction.",
            "Porting the noise reduction filter and audio chunk splitting logic is essential to improve STT transcription accuracy from audio samples.",
            "To prevent API timeouts during this process, large-scale audio processing must be designed as asynchronous queue tasks.",
            "The QA team should prepare to initiate comprehensive scenario tests across all multi-language UI interfaces immediately after deployment.",
            "We will also review the database entity design, checking relationships among Project, Meeting, TaskCandidate, AiSummary, SttTranscript, and KeyTerm entities.",
            "Especially, since data integrity is crucial for task candidate entities and status change audit logs, thoroughly test transaction rollback scenarios.",
            "Regarding deployment environment configurations, let's use .env files to prevent exposing personal PC environment variables and carefully manage GitHub secrets.",
            "Please also update the shared documentation with guidelines on CORS settings and API endpoint version management between development and staging servers.",
            "We will also check user feedback implementations. To improve dashboard loading speed, prevent unnecessary re-rendering and actively introduce memoization.",
            "To prevent layout breakage in mobile responsive designs, redefining media query breakpoints and conducting real-device testing are mandatory.",
            "Lastly, please aim to achieve a unit test coverage of over 80 percent for your assigned modules.",
            "Are there any additional difficulties regarding this week's schedule or technical implementations?",
            "We will collect feedback from all team members and reflect it in next week's sprint planning.",
            "Multi-language support is our core competitive advantage, so let's not overlook minor font breakages or alignment issues.",
            "Especially, adjusting text box heights in the Arabic RTL environment is trickier than expected, so cooperate closely with the design team.",
            "To reduce server costs, let's disable unnecessary logs and establish a monitoring system in the production environment.",
            "All agenda items have been discussed. Let's wrap up today's meeting and focus on our respective tasks."
        ],
        "file": "meeting_5min_en.mp3"
    },
    {
        "lang": "ja",
        "texts": [
            "それでは、エコツリーインターンシップPMSチームプロジェクトの週次進捗およびアーキテクチャレビューミーティングを開始します。",
            "会議の冒頭に、先週デプロイされたダッシュボードのテーマ切り替え機能の成果をまず共有いたします。",
            "現在、韓国語と英語のトップダウンおよびアジャイルレイアウトの適用は完全に完了しております。",
            "しかし、アラビア語のRTLレイアウト適用プロセスにおいて、CSSスタイルの競合とDOMミラーリングの問題が依然として発生しております。",
            "この問題についてキム開発者、クラスベースのスタイリングで構造を全面的に改善する過程で予想される副作用は何でしょうか？",
            "キム開発者：はい、構造を改善することで既存のCSSファイルの依存関係が崩れる懸念はありますが、保守性の観点から長期的には必ず必要な作業だと考えております。",
            "よろしいです。それでは、レイアウト整列時にマージンやパディングの方向反転の漏れがないよう、入念にご確認をお願いいたします。",
            "次の議題は、AI音声および画像議事録自動化パイプラインの連携テストです。",
            "Whisper V3とGeminiビジョンモデルを活用し、議事録の文字起こし、要約、主要用語の抽出までのプロセスが核心となります。",
            "音声サンプルを通じたSTT文字起こし精度を高めるため、ノイズ除去フィルターと音声チャンク分割ロジックの移植が不可欠です。",
            "この過程でAPIタイムアウトを防ぐため、大容量オーディオ処理は必ず非同期キュータスクとして設計しなければなりません。",
            "QAチームでは、デプロイ直後に多言語UIインターフェース全般に対するシナリオテストを開始できるよう準備をお願いいたします。",
            "データベースエンティティ設計のレビューも行います。プロジェクト、ミーティング、タスク候補、AI要約、STTトランスクリプト、主要用語エンティティ間の関係を点検します。",
            "特に、タスク候補エンティティとステータス変更履歴の監査ログはデータ整合性が非常に重要であるため、トランザクションロールバックシナリオを徹底的に点検してください。",
            "デプロイ環境設定に関して、個人のPC環境変数の露出を防ぐために.envファイルを使用し、GitHubシークリットの管理を徹底しましょう。",
            "開発サーバーとステージングサーバー間のCORS設定およびAPIエンドポイントのバージョン管理ガイドラインも、共有ドキュメントにアップデートをお願いします。",
            "ユーザーフィードバックの反映事項も点検します。ダッシュボードの読み込み速度改善のため、不要な再レンダリングを防止し、メモ化を積極的に導入してください。",
            "モバイルレスポンシブレイアウトの崩れを防ぐために、メディアクエリブレークポイントを再定義し、実機テストも必須となります。",
            "最後に、各自が担当するモジュールの単体テストカバレッジを80パーセント以上達成していただくようお願いいたします。",
            "今週の日程や技術的な実装において、追加で困難な部分はございませんでしょうか？",
            "チームメンバー全体の意見を集約し、来週のスプリント計画に反映させるようにいたします。",
            "多言語対応は我々のプロジェクトの核心的な競争力であるため、些細なフォントの崩れや整列の問題も見逃さないようにしましょう。",
            "特にアラビア語のRTL環境におけるテキストボックスの高さ調整が予想以上に難しいため、デザインチームと密接に協力してください。",
            "サーバーコスト削減のため、不要なログは無効化し、プロダクション環境でのモニタリング体制を構築しましょう。",
            "すべての議題が議論されました。本日のミーティングはこれで終了とし、各自担当する業務に集中してください。"
        ],
        "file": "meeting_5min_ja.mp3"
    },
    {
        "lang": "zh-cn",
        "texts": [
            "现在开始 埃코트리 实习生 PMS 团队项目周进度及架构评审会议。",
            "在会议开始之前，我想先分享一下上周部署的仪表盘主题切换功能的成果。",
            "目前，韩语和英语的自上而下及敏捷布局已经完美实现。",
            "但在应用阿拉伯语 RTL 布局的过程中，CSS 样式冲突和 DOM 镜像问题仍然存在。",
            "针对这个问题，金开发人员，在使用基于类的样式完全重构结构的过程中，预计会有哪些副作用？",
            "金开发人员：是的，改善结构可能会破坏现有 CSS 文件的依赖关系，但我认为从长期维护的角度来看，这是必不可少的工作。",
            "很好。那么请仔细检查，确保在布局对齐时没有遗漏边距和填充方向的反转。",
            "下一个议题是 AI 语音和图像会议纪要自动化流水线的集成测试。",
            "核心流程是利用 Whisper V3 和 Gemini 视觉模型进行转写、摘要和关键词提取。",
            "为了提高通过音频样本进行 STT 转写的准确性，移植降噪滤波器和音频分块逻辑是必不可少的。",
            "在此过程中，为了防止 API 超时，必须将大容量音频处理设计为异步队列任务。",
            "测试团队请做好准备，以便在部署后立即对所有多语言 UI 界面进行全面的场景测试。",
            "我们还将进行数据库实体设计审查，检查项目、会议、任务候选、AI 摘要、STT 转写和关键词实体之间的关系。",
            "特别是，由于任务候选实体和状态变更审计日志的数据完整性非常重要，请彻底检查事务回滚场景。",
            "关于部署环境配置，为了防止暴露个人电脑环境变量，让我们使用 .env 文件并严格管理 GitHub 密钥。",
            "也请在共享文档中更新有关开发服务器和测试服务器之间的 CORS 设置和 API 端点版本管理的指南。",
            "我们还将检查用户反馈的实施情况。为了提高仪表盘加载速度，请防止不必要的重新渲染并积极引入记忆化。",
            "为了防止移动端响应式布局崩溃，重新定义媒体查询断点并进行真实设备测试是必不可少的。",
            "最后，请确保各自负责模块的单元测试覆盖率达到 80% 以上。",
            "大家在本周的日程安排或技术实现上还有其他困难吗？",
            "我们将收集全体团队成员的意见，并将其反映在下周的冲刺计划中。",
            "多语言支持是我们项目核心竞争力，因此不要放过任何微小的字体破损或对齐问题。",
            "特别是阿拉伯语 RTL 环境下的文本框高度调整比预期要棘手，请与设计团队紧密合作。",
            "为了降低服务器成本，让我们禁用不必要的日志并在生产环境中建立监控体系。",
            "所有议题都已讨论完毕。今天的会议就到这里，请大家专注于各自负责的工作。"
        ],
        "file": "meeting_5min_zh.mp3"
    },
    {
        "lang": "ar",
        "texts": [
            "لنبدأ اجتماع التقدم الأسبوعي ومراجعة البنية الهندسية لمشروع نظام إدارة المشاريع الخاصة بتدريب إيكوتري.",
            "قبل أن نتعمق في جدول الأعمال، أود مشاركة نتائج أداء ميزة تبديل سمات لوحة المعلومات التي تم نشرها الأسبوع الماضي.",
            "حالياً، تم تنفيذ تخطيطات من أعلى لأسفل والتخطيطات الرشيقة للغة الكورية والإنجليزية بشكل كامل.",
            "ومع ذلك، ما زلنا نواجه تعارضات في أنماط CSS ومشاكل انعكاس DOM أثناء عملية تطبيق تخطيط RTL للغة العربية.",
            "فيما يتعلق بهذه المشكلة، المطور كيم، ما هي الآثار الجانبية المتوقعة عند إعادة هيكلة البنية بالكامل باستخدام الأنماط المستندة إلى الفئات؟",
            "المطور كيم: حسنًا، قد يؤدي تحسين البنية إلى كسر تبعيات ملفات CSS الحالية، لكني أعتقد أنها مهمة ضرورية على المدى الطويل للصيانة.",
            "جيد. يرجى التحقق بدقة من عدم وجود أي سهو في عكس اتجاهات الهوامش والحشو أثناء محاذاة التخطيط.",
            "البند التالي في جدول الأعمال هو اختبار التكامل لخطوط أتمتة محاضر الاجتماعات الصوتية والصورية بالذكاء الاصطناعي.",
            "تتضمن العملية الأساسية استخدام نماذج Whisper V3 و Gemini لنسخ الاجتماعات وتلخيصها واستخراج المصطلحات الرئيسية.",
            "يعد نقل مرشح تقليل الضوضاء ومنطق تقسيم مقاطع الصوت أمرًا أساسيًا لتحسين دقة النسخ الصوتي من عينات الصوت.",
            "ولمنع انتهاء مهلة واجهة برمجة التطبيقات خلال هذه العملية، يجب تصميم معالجة الصوت واسع النطاق كمهام قائمة انتظار غير同期.",
            "يجب على فريق ضمان الجودة الاستعداد لبدء اختبارات سيناريو شاملة عبر واجهات المستخدم متعددة اللغات فور النشر.",
            "سنقوم أيضًا بمراجعة تصميم كيانات قاعدة البيانات، والتحقق من العلاقات بين كيانات المشروع، والاجتماع، ومهام الترشيح، وملخص الذكاء الاصطناعي، ونسخ STT، والمصطلحات الرئيسية.",
            "على وجه الخصوص، نظرًا لأن سلامة البيانات بالغة الأهمية لكيانات مهام الترشيح وسجلات تدقيق تغيير الحالة، يرجى اختبار سيناريوهات تراجع المعاملات بدقة.",
            "فيما يتعلق بإعدادات بيئة النشر، دعنا نستخدم ملفات .env لمنع كشف متغيرات بيئة الكمبيوتر الشخصي وإدارة أسرار GitHub بعناية.",
            "يرجى أيضًا تحديث الوثائق المشتركة بالإرشادات المتعلقة بإعدادات CORS وإدارة إصدار نقاط نهاية API بين خيمني التطوير والتجربة.",
            "سنقوم أيضًا التحقق من تنفيذ تعليقات المستخدمين. لتحسين سرعة تحميل لوحة المعلومات، يرجى منع إعادة العرض غير الضرورية وإدخال تقنيات التخزين المؤقت.",
            "ولمنع كسر التخطيط في التصاميم المتجاوبة للأجهزة المحمولة، يعد إعادة تحديد نقاط الاستعلام واختبار الأجهزة الحقيقية أمرًا إلزاميًا.",
            "أخيرًا، يرجى السعي لتحقيق تغطية اختبار وحدة بنسبة تزيد عن 80 بالمائة للوحدات المخصصة لك.",
            "هل هناك أي صعوبات إضافية تتعلق بجدول أعمال هذا الأسبوع أو التنفيذ التقني؟",
            "سنقوم جمع آراء جميع أعضاء الفريق وعكسها في تخطيط العدو للأسبوع القادم.",
            "يعد دعم اللغات المتعددة ميزتنا التنافسية الأساسية، لذلك دعونا لا نتغاضى عن أي كسور طفيفة في الخطوط أو مشكلات المحاذاة.",
            "خاصة أن ضبط ارتفاع مربع النص في بيئة RTL العربية أصبح أصعب مما كان متوقعًا، لذا يرجى التعاون بشكل وثيق مع فريق التصميم.",
            "ولتقليل تكاليف الخادم، دعنا نقوم بتعطيل السجلات غير الضرورية وإنشاء نظام مراقبة في بيئة الإنتاج.",
            "تمت مناقشة جميع بنود جدول الأعمال. لننه اجتماع اليوم ونركز على مهامنا الخاصة."
        ],
        "file": "meeting_5min_ar.mp3"
    }
]

output_dir = Path("audio_samples")
output_dir.mkdir(exist_ok=True)

for item in scenarios:
    speech_file_path = output_dir / item["file"]
    print(f"Generating full 6+ min long {item['lang']} audio...")
    
    temp_files = []
    
    for i, text_chunk in enumerate(item["texts"]):
        temp_path = output_dir / f"temp_{item['lang']}_{i}.mp3"
        tts = gTTS(text=text_chunk, lang=item["lang"])
        tts.save(temp_path)
        temp_files.append(temp_path)
    
    with open(speech_file_path, "wb") as outfile:
        for temp_file in temp_files:
            with open(temp_file, "rb") as infile:
                outfile.write(infile.read())
            temp_file.unlink()
            
    print(f"Successfully created 6+ min file: {speech_file_path}")

print("모든 언어별 6분 이상 분량 회의록 음성 파일 생성 완료!")