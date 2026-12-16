# Trực quan hóa và dự báo ngắn hạn PM₂.₅ tại Việt Nam

**Hỗ trợ quản lý môi trường và cảnh báo sức khỏe cộng đồng**

Dự án xây dựng quy trình phân tích, dự báo và trực quan hóa chất lượng không khí tại Việt Nam. Mục tiêu là chuyển dữ liệu quan trắc và dữ liệu khí tượng thành thông tin dễ hiểu, có thể kiểm tra và hữu ích cho hai nhóm người dùng: **cán bộ quản lý môi trường** và **chuyên viên y tế trường học**.

> **Quy mô dữ liệu được mô tả:** khoảng 3.563.098 dòng dữ liệu thô công khai. Đây là con số theo mô tả đồ án, chưa phải kết quả kiểm kê độc lập từ mã nguồn trong repository.

---

## Mục lục

1. [Tổng quan dự án](#1-tổng-quan-dự-án)
2. [Bài toán và câu hỏi nghiên cứu](#2-bài-toán-và-câu-hỏi-nghiên-cứu)
3. [Hai nhóm người dùng](#3-hai-nhóm-người-dùng)
4. [Nguyên tắc khoa học và dữ liệu](#4-nguyên-tắc-khoa-học-và-dữ-liệu)
5. [Nguồn dữ liệu](#5-nguồn-dữ-liệu)
6. [Kiến trúc và luồng xử lý](#6-kiến-trúc-và-luồng-xử-lý)
7. [Các bước phân tích](#7-các-bước-phân-tích)
8. [Dự báo PM₂.₅ ngày tiếp theo](#8-dự-báo-pm₂₅-ngày-tiếp-theo)
9. [Dashboard và thiết kế trực quan](#9-dashboard-và-thiết-kế-trực-quan)
10. [Trạng thái, hạn chế và hướng phát triển](#10-trạng-thái-hạn-chế-và-hướng-phát-triển)
11. [Tái lập và cách chạy dự án](#11-tái-lập-và-cách-chạy-dự-án)
12. [Cấu trúc repository dự kiến](#12-cấu-trúc-repository-dự-kiến)
13. [Thuật ngữ](#13-thuật-ngữ)
14. [Nguồn tham khảo](#14-nguồn-tham-khảo)

---

## 1. Tổng quan dự án

PM₂.₅ là bụi mịn có đường kính khí động học không lớn hơn 2,5 micromet. Đây là một chỉ số quan trọng trong theo dõi chất lượng không khí và đánh giá nguy cơ sức khỏe liên quan đến ô nhiễm không khí.

Dự án hướng tới xây dựng một quy trình đầu-cuối (end-to-end), từ dữ liệu đầu vào đến kết quả phân tích, mô hình dự báo và dashboard. Sản phẩm không chỉ là một mô hình dự báo, mà là một quy trình dữ liệu có thể giải thích, kiểm tra và tái lập.

Hệ thống cần giúp trả lời hai câu hỏi thực tế:

- **Ở góc độ quản lý:** Khu vực, mùa hoặc năm nào có tình trạng PM₂.₅ đáng quan tâm để hỗ trợ ưu tiên theo dõi và can thiệp?
- **Ở góc độ trường học:** Chất lượng không khí gần đây ra sao và dự báo ngày tiếp theo cho biết điều gì về khả năng chạm hoặc vượt ngưỡng tham chiếu?

## 2. Bài toán và câu hỏi nghiên cứu

### Q1 — PM₂.₅ biến động theo thời gian như thế nào?

Phân tích sự khác biệt của PM₂.₅ theo giờ trong ngày, ngày trong tuần, mùa và năm. Mục đích là nhận diện nhịp biến động và các giai đoạn cần chú ý. Kết quả mô tả cần đi kèm thông tin về số lượng quan sát và dữ liệu thiếu để tránh diễn giải quá mức.

### Q2 — PM₂.₅ liên hệ như thế nào với điều kiện khí tượng?

Khảo sát mối liên hệ thống kê giữa PM₂.₅ và các biến thời tiết có sẵn, chẳng hạn nhiệt độ, độ ẩm, gió và lượng mưa.

**Giới hạn diễn giải:** tương quan hoặc liên hệ thống kê không tự chứng minh quan hệ nhân quả. Kết quả ở phần này được trình bày như bằng chứng mô tả, không kết luận rằng một biến khí tượng trực tiếp gây ra thay đổi PM₂.₅.

### Q3 — Có thể dự báo PM₂.₅ trung bình ngày tiếp theo (D+1) với độ tin cậy nào?

Xây dựng và đánh giá mô hình dự báo trung bình ngày kế tiếp. Không chỉ đánh giá sai số điểm, dự án còn quan tâm đến khoảng dự báo và độ phủ thực tế của khoảng đó.

Các câu hỏi đánh giá chính:

- Mô hình có tốt hơn phương pháp dự báo cơ sở (persistence) hay không?
- Sai số dự báo có ổn định trên tập kiểm tra hay không?
- Khoảng dự báo danh nghĩa 80% và 95% có độ phủ thực tế phù hợp hay không?
- Người dùng có được cảnh báo rõ về dữ liệu mới nhất, tình trạng trạm và bất định dự báo hay không?

## 3. Hai nhóm người dùng

Dashboard được định hướng theo hai tình huống sử dụng khác nhau. Hai nhóm người dùng có nhu cầu thông tin khác nhau nên không nên ép tất cả thông tin vào một màn hình duy nhất.

| Nội dung | User Story 1 — Quản lý môi trường | User Story 2 — Y tế trường học |
|---|---|---|
| Người dùng | Cán bộ quản lý môi trường | Chuyên viên y tế trường học |
| Mục tiêu | So sánh khu vực, mùa và năm để hỗ trợ xác định nơi/thời điểm cần ưu tiên | Theo dõi diễn biến gần đây và tham khảo dự báo ngày tiếp theo |
| Góc nhìn thời gian | Dài hạn: năm, mùa | Ngắn hạn: giờ, ngày tiếp theo |
| Nội dung chính | Bản đồ, so sánh địa phương, số ngày vượt ngưỡng tham chiếu, xu hướng | Chuỗi thời gian, số liệu gần nhất, dự báo D+1 và khoảng dự báo |
| Cảnh báo quan trọng | Phân biệt số đo trạm với dữ liệu mô hình; nêu rõ độ phủ dữ liệu | Nêu ngày dữ liệu mới nhất, tình trạng trạm và bất định dự báo |

### Tiêu chí chấp nhận được định hướng

**US1 — Quản lý môi trường**

- Có thể xem và so sánh số ngày vượt ngưỡng tham chiếu theo địa phương, năm và mùa, trong phạm vi dữ liệu hỗ trợ.
- Mọi lớp bản đồ hoặc biểu đồ sử dụng CAMS phải ghi rõ đó là **dữ liệu mô hình**.
- Địa phương sử dụng chung ô lưới CAMS phải được chú thích để người xem không hiểu nhầm đó là các phép đo độc lập.
- Các câu hỏi quản lý mẫu có thể được trả lời với tối đa ba thao tác lọc hoặc chọn.

**US2 — Y tế trường học**

- So sánh LightGBM với persistence trên thiết kế đánh giá hồi cứu đã xác định.
- Báo cáo MAE và khoảng tin cậy bootstrap cho chênh lệch sai số giữa hai phương pháp.
- Đánh giá độ phủ thực tế của khoảng dự báo 80% và 95%; mục tiêu sai lệch không quá ±5 điểm phần trăm so với mức danh nghĩa.
- Hiển thị rõ ngày dữ liệu mới nhất và cảnh báo khi dữ liệu trạm không đủ điều kiện.
- Giúp người dùng xác định dự báo có chạm hoặc vượt ngưỡng tham chiếu hay không.

Các tiêu chí trên là **mục tiêu nghiệm thu của đồ án**, không mặc nhiên có nghĩa là mọi tiêu chí đã được kiểm thử hoặc đạt được. Trạng thái thực tế cần được cập nhật bằng kết quả chạy và kiểm thử.

## 4. Nguyên tắc khoa học và dữ liệu

1. **Không chỉnh sửa dữ liệu thô.** Dữ liệu tải về được lưu riêng và giữ nguyên; mọi biến đổi phải tạo ra dữ liệu dẫn xuất ở khu vực khác.
2. **Phân biệt nguồn dữ liệu.** Số đo quan trắc, dữ liệu khí tượng tái phân tích và dữ liệu mô hình CAMS phải có nhãn riêng.
3. **Không đánh đồng trạm đo.** Sai số và đánh giá dự báo phải gắn với đúng trạm, đúng giai đoạn và đúng tập dữ liệu; không gộp kết quả giữa các trạm nếu chưa có lý do thống kê rõ ràng.
4. **Công khai dữ liệu thiếu.** Không che giấu tỷ lệ thiếu, khoảng trống thời gian hoặc các bước nội suy.
5. **Định lượng bất định.** Ước lượng cần có khoảng tin cậy hoặc khoảng dự báo đã hiệu chỉnh bất định khi phương pháp cho phép.
6. **Tránh diễn giải nhân quả sai.** Phân tích liên hệ khí tượng chỉ hỗ trợ nhận diện mối liên hệ thống kê.
7. **Có thể truy nguyên.** Mỗi kết quả nên truy ngược được về nguồn dữ liệu, bước xử lý, cấu hình và phiên bản mã.
8. **Nêu rõ giới hạn.** Không trình bày mục tiêu, giả định hoặc kết quả dự kiến như kết quả đã được xác minh.

## 5. Nguồn dữ liệu

Dự án được mô tả là sử dụng các nguồn sau. Việc sử dụng một nguồn không đồng nghĩa mọi trường dữ liệu của nguồn đó đã được tải hoặc xác minh đầy đủ.

| Nguồn | Vai trò | Cách diễn giải |
|---|---|---|
| [OpenAQ](https://openaq.org/) | Dữ liệu quan trắc chất lượng không khí, trong đó có PM₂.₅ | Số đo quan trắc; cần giữ thông tin trạm, thời gian và đơn vị |
| [Open-Meteo](https://open-meteo.com/) | Bổ sung biến khí tượng | Dữ liệu thời tiết tái phân tích hoặc dữ liệu nguồn tương ứng; phải ghi rõ loại dữ liệu |
| [Open-Meteo Air Quality API / CAMS](https://open-meteo.com/en/docs/air-quality-api) | Dữ liệu chất lượng không khí từ mô hình CAMS | Dữ liệu mô hình, không phải số đo trực tiếp tại trạm |
| [Natural Earth](https://www.naturalearthdata.com/) | Ranh giới địa lý phục vụ bản đồ | Lớp nền địa lý; cần ghi nhận phiên bản và phép ghép không gian |

### Ba loại dữ liệu không được nhầm lẫn

- **Quan trắc thực tế:** giá trị do trạm đo ghi nhận.
- **Khí tượng tái phân tích:** dữ liệu khí tượng được tái dựng từ mô hình và quan sát theo phương pháp của nhà cung cấp.
- **CAMS:** sản phẩm mô hình chất lượng không khí; không được trình bày như phép đo tại trạm.

Khi ghép dữ liệu theo vị trí hoặc thời gian, cần ghi rõ quy tắc ghép, độ phân giải không gian, múi giờ và khả năng nhiều địa phương dùng chung một ô lưới.

## 6. Kiến trúc và luồng xử lý

Thiết kế tổng thể đi theo **luồng dữ liệu một chiều**: dữ liệu nguồn → kiểm tra toàn vẹn → kiểm tra chất lượng → làm sạch → phân tích và mô hình → dashboard và báo cáo.

~~~mermaid
flowchart TD
    A["Nguồn dữ liệu công khai"] --> B["Tải dữ liệu"]
    B --> C["data/raw — dữ liệu gốc"]
    C --> D["Kiểm tra toàn vẹn SHA-256"]
    D --> E["Báo cáo chất lượng dữ liệu"]
    E --> F["Làm sạch và chuẩn hóa"]
    F --> G["data/processed — dữ liệu đã xử lý"]
    G --> H["Phân tích dữ liệu thiếu"]
    G --> I["EDA và phân tích bất định"]
    G --> J["Mô hình dự báo D+1"]
    H --> K["Kết quả phân tích"]
    I --> K
    J --> K
    K --> L["Dashboard hai nhóm người dùng"]
    K --> M["Báo cáo và kiểm tra nghiệm thu"]
~~~

### Các giai đoạn chính

| Giai đoạn | Nhiệm vụ | Đầu ra mong muốn |
|---|---|---|
| 0 — Thu thập | Tải OpenAQ, dữ liệu khí tượng/CAMS và bản đồ nền | Dữ liệu nguồn trong data/raw/ |
| 1 — Toàn vẹn và chất lượng | Kiểm tra checksum, cấu trúc, mã thiếu, thời gian và chất lượng | Báo cáo chất lượng, nhật ký kiểm tra |
| 2 — Chuẩn hóa | Chuẩn hóa thời gian, đơn vị, định danh trạm và biến dữ liệu | Dữ liệu có cấu trúc nhất quán |
| 3 — Làm sạch | Gắn cờ chất lượng, áp dụng quy tắc đủ dữ liệu và nội suy có giới hạn | data/processed/ và từ điển dữ liệu |
| 4 — Phân tích | Phân tích thiếu, EDA, khí tượng và bất định | Bảng, biểu đồ và kết quả phân tích |
| 5 — Mô hình | Persistence, LightGBM và hiệu chỉnh khoảng dự báo | Dự báo, sai số và khoảng dự báo |
| 6 — Trình bày | Dashboard theo hai User Story và kiểm tra khả năng tiếp cận | Giao diện trực quan |
| 7 — Nghiệm thu | Kiểm tra số liệu, tái lập và xuất báo cáo | Báo cáo kết quả và danh sách giới hạn |

Tên giai đoạn ở bảng trên mô tả luồng chức năng ở mức tổng thể. Tên script, thứ tự thực thi chi tiết và đầu ra chính xác cần được đối chiếu với mã nguồn khi repository có các file triển khai.

## 7. Các bước phân tích

### 7.1. Kiểm tra toàn vẹn và chất lượng

Trước khi phân tích, cần kiểm tra:

- File có tồn tại, đọc được và đúng định dạng không?
- Kích thước, số dòng và cấu trúc cột có phù hợp không?
- Có bản ghi trùng lặp hoặc timestamp bất thường không?
- Mã thiếu và giá trị ngoài phạm vi hợp lý được biểu diễn thế nào?
- Múi giờ và đơn vị đo có nhất quán không?
- Dữ liệu có thay đổi so với bản đã tải trước đó không?

Checksum SHA-256 có thể dùng để nhận diện thay đổi của file. Checksum xác nhận tính nhất quán của nội dung file, không chứng minh bản thân số liệu là chính xác về mặt khoa học.

### 7.2. Sàng lọc trạm đo

Việc chọn trạm cần có quy tắc minh bạch và có thể tái lập. Các yếu tố nên được báo cáo gồm:

- Số lượng bản ghi và khoảng thời gian quan trắc.
- Tỷ lệ thiếu theo trạm và theo giai đoạn.
- Mức độ liên tục của chuỗi thời gian.
- Tính hợp lệ của tọa độ, định danh và đơn vị.
- Các tiêu chí loại trạm hoặc loại quan sát, kèm lý do.

Không nên chỉ giữ những trạm cho kết quả đẹp. Mọi quyết định sàng lọc cần được ghi lại để người đọc hiểu dữ liệu nào đã được đưa vào phân tích.

### 7.3. Làm sạch và chuẩn hóa

Các thao tác xử lý được định hướng gồm:

- Chuẩn hóa timestamp về múi giờ Việt Nam (UTC+7) cho phân tích theo giờ/ngày.
- Giữ thông tin thời gian gốc để có thể truy nguyên.
- Gắn cờ chất lượng thay vì âm thầm xóa các quan sát đáng ngờ.
- Áp dụng quy tắc số giờ quan trắc tối thiểu cho một ngày hợp lệ.
- Chỉ nội suy các khoảng trống ngắn khi phù hợp; ghi rõ vị trí và phương pháp nội suy.
- Không nội suy qua các khoảng thiếu dài hoặc dùng nội suy để tạo ra cảm giác dữ liệu đầy đủ.

Trong thiết kế ban đầu có nêu ngưỡng **ít nhất 18 giờ/ngày** và nội suy khoảng trống **không quá 3 giờ**. Đây là các quy tắc dự kiến cần được xác nhận trong mã và kiểm thử trước khi xem là cấu hình chính thức.

### 7.4. Phân tích dữ liệu thiếu và bất định

Tỷ lệ thiếu cần được mô tả theo trạm, thời gian và biến. Phân tích nên trả lời:

- Thiếu tập trung ở trạm hoặc giai đoạn nào?
- Mức thiếu có thay đổi theo giờ, mùa hoặc năm không?
- Kết quả thống kê có nhạy với cách xử lý thiếu không?
- Khoảng bất định có đủ rộng để phản ánh mức độ không chắc chắn không?

Bootstrap theo khối thời gian có thể được sử dụng khi cần bảo toàn một phần cấu trúc phụ thuộc theo thời gian. Cần nêu rõ cách chia khối, số lần lấy mẫu, thống kê được tính và cách xây dựng khoảng tin cậy.

### 7.5. Khám phá nhịp biến động và khí tượng

Phân tích khám phá (EDA) tập trung vào phân phối PM₂.₅, xu hướng theo thời gian, khác biệt giữa trạm và mối liên hệ với biến khí tượng.

Mỗi biểu đồ nên cung cấp tối thiểu:

- Tên đại lượng và đơn vị.
- Khoảng thời gian và phạm vi không gian.
- Số quan sát hoặc số trạm được sử dụng.
- Nhãn nguồn dữ liệu.
- Chú thích về dữ liệu thiếu, nội suy hoặc giới hạn so sánh nếu có.

### 7.6. So sánh không gian với CAMS

CAMS có thể bổ sung góc nhìn không gian ở những nơi mạng lưới trạm quan trắc chưa đầy đủ. Tuy nhiên:

- CAMS phải được gắn nhãn **MÔ HÌNH** ở mọi biểu đồ và bản đồ liên quan.
- Không trộn giá trị CAMS với số đo trạm thành một chuỗi quan trắc duy nhất.
- Phải công khai độ phân giải lưới và cách ánh xạ địa phương vào ô lưới.
- Nếu nhiều địa phương dùng chung một ô lưới, cần đánh dấu điều đó trên bản đồ hoặc chú giải.
- So sánh CAMS với trạm cần nêu rõ cách ghép thời gian, vị trí và giới hạn đại diện không gian.

## 8. Dự báo PM₂.₅ ngày tiếp theo

### 8.1. Bài toán dự báo

Mục tiêu là dự báo **PM₂.₅ trung bình ngày kế tiếp (D+1)** dựa trên dữ liệu sẵn có tại thời điểm dự báo. Cần bảo đảm không sử dụng thông tin tương lai trong đặc trưng đầu vào, chia tập dữ liệu theo thời gian và đánh giá trên giai đoạn chưa được dùng để huấn luyện.

### 8.2. Mô hình đối chứng và mô hình học máy

Dự án định hướng so sánh ít nhất hai phương pháp:

- **Persistence:** dùng giá trị gần nhất hoặc quy tắc duy trì được định nghĩa trước làm dự báo cơ sở.
- **LightGBM:** mô hình học máy dạng gradient boosting trên cây quyết định.

Persistence là mốc đối chứng quan trọng: mô hình phức tạp chỉ có ý nghĩa nếu chứng minh được lợi ích so với một phương pháp đơn giản, phù hợp với cấu trúc dữ liệu.

### 8.3. Đánh giá sai số

Chỉ số được định hướng sử dụng là MAE:

$$
\mathrm{MAE}=\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat y_i|.
$$

Trong đó, yᵢ là giá trị quan trắc và ŷᵢ là giá trị dự báo. Đơn vị MAE phải trùng với đơn vị PM₂.₅ của dữ liệu đánh giá.

Khi so sánh LightGBM với persistence, nên báo cáo:

- MAE của từng phương pháp trên cùng tập kiểm tra.
- Chênh lệch MAE theo quy ước dấu được ghi rõ.
- Khoảng tin cậy bootstrap của chênh lệch.
- Số mẫu, giai đoạn kiểm tra và trạm được đánh giá.

Không gộp sai số của nhiều trạm nếu điều đó che khuất sự khác biệt về chất lượng dữ liệu hoặc hiệu năng theo địa điểm.

### 8.4. Khoảng dự báo và hiệu chỉnh bất định

Dự báo điểm không thể hiện đầy đủ độ không chắc chắn. Vì vậy, hệ thống hướng tới cung cấp khoảng dự báo, với các mức danh nghĩa như 80% và 95%.

Conformalized Quantile Regression (CQR) là một hướng hiệu chỉnh khoảng dự báo được đồ án lựa chọn khảo sát. Việc báo cáo cần phân biệt:

- Mức bao phủ danh nghĩa (ví dụ 80%).
- Độ phủ thực tế đo trên tập kiểm tra.
- Độ rộng trung bình của khoảng dự báo.
- Phương pháp chia dữ liệu và hiệu chỉnh.
- Các điều kiện mà bảo đảm lý thuyết hoặc diễn giải thống kê phụ thuộc vào.

Mục tiêu nghiệm thu được nêu là độ phủ thực tế lệch không quá ±5 điểm phần trăm so với mức danh nghĩa. Đây là tiêu chí cần kiểm chứng, không phải cam kết rằng mọi trạm và mọi giai đoạn đều đạt.

### 8.5. Cảnh báo cho người dùng

Dashboard cần trình bày dự báo cùng ngữ cảnh:

- Ngày và thời điểm dữ liệu mới nhất.
- Trạm hoặc khu vực đang xem.
- Giá trị dự báo và đơn vị.
- Khoảng dự báo.
- Ngưỡng tham chiếu đang sử dụng.
- Trạng thái chạm/vượt ngưỡng theo dự báo.
- Cảnh báo khi dữ liệu đầu vào thiếu, cũ hoặc không đạt điều kiện.

Thông tin này hỗ trợ người dùng cân nhắc hoạt động và theo dõi chất lượng không khí; không thay thế hướng dẫn y tế, cảnh báo chính thức hoặc quyết định của cơ quan có thẩm quyền.

## 9. Dashboard và thiết kế trực quan

### 9.1. Dashboard cho quản lý môi trường

Trang này ưu tiên bức tranh tổng quan và so sánh:

- Bản đồ phân bố theo địa phương.
- So sánh theo năm và mùa.
- Số ngày vượt ngưỡng tham chiếu.
- Xu hướng dài hạn.
- Phân biệt dữ liệu trạm đo và dữ liệu CAMS.
- Chú giải các địa phương có chung ô lưới mô hình.

### 9.2. Dashboard cho y tế trường học

Trang này ưu tiên quyết định ngắn hạn:

- Diễn biến PM₂.₅ theo giờ và ngày.
- Giá trị quan trắc gần nhất.
- Ngày cập nhật dữ liệu.
- Dự báo trung bình ngày tiếp theo.
- Khoảng dự báo 80%/95% nếu đã được hiệu chỉnh và đánh giá.
- Trạng thái so với ngưỡng tham chiếu.
- Cảnh báo tình trạng dữ liệu của trạm.

### 9.3. Ngưỡng tham chiếu

Khi hiển thị ngưỡng, giao diện phải ghi rõ:

- Tổ chức hoặc văn bản ban hành.
- Phiên bản/năm áp dụng.
- Khoảng thời gian trung bình (ví dụ trung bình ngày hay trung bình năm).
- Đơn vị đo.
- Mục đích sử dụng và giới hạn diễn giải.

Không so sánh trực tiếp một giá trị trung bình theo giờ với ngưỡng được định nghĩa cho trung bình ngày hoặc trung bình năm. Ngưỡng QCVN và hướng dẫn WHO cần được trình bày riêng, không gộp thành một chuẩn duy nhất.

### 9.4. Màu sắc và khả năng tiếp cận

Thiết kế trực quan cần ưu tiên khả năng đọc và diễn giải chính xác:

- Không chỉ dùng màu sắc để truyền tải trạng thái; bổ sung nhãn, ký hiệu hoặc văn bản.
- Kiểm tra độ tương phản và khả năng đọc trên màn hình nhỏ.
- Dùng thang màu có thứ tự rõ ràng, hạn chế gây hiểu nhầm về mức độ.
- Kiểm tra biểu đồ ở chế độ thang xám và với các dạng khiếm khuyết nhận biết màu phổ biến.
- Dùng cùng một quy ước màu cho cùng một ý nghĩa trên toàn dashboard.

Bảng màu HSL có thể được dùng như một cách xây dựng màu có hệ thống, nhưng việc chọn màu cần được kiểm tra bằng tiêu chí tương phản và khả năng tiếp cận, không chỉ dựa vào giá trị HSL.

## 10. Trạng thái, hạn chế và hướng phát triển

### 10.1. Điều đã xác định trong thiết kế

- Bài toán gồm ba câu hỏi nghiên cứu Q1–Q3.
- Dashboard phục vụ hai nhóm người dùng US1 và US2.
- Quy trình được thiết kế theo luồng dữ liệu một chiều.
- Các nguồn dữ liệu được phân biệt theo bản chất: quan trắc, khí tượng và mô hình.
- Dự báo D+1 được định hướng so sánh LightGBM với persistence.
- Độ bất định và độ phủ khoảng dự báo là một phần của đánh giá.

### 10.2. Những nội dung README này chưa xác nhận

Repository tại thời điểm tạo tài liệu chưa cung cấp mã nguồn để đối chiếu. Vì vậy, README **không khẳng định** các nội dung sau đã hoàn thành:

- Tải và lưu đầy đủ dữ liệu nguồn.
- Kiểm tra checksum và báo cáo chất lượng tự động.
- Hoàn tất quy trình làm sạch với các ngưỡng đã nêu.
- Tạo đầy đủ từ điển dữ liệu.
- Hoàn tất phân tích dữ liệu thiếu, bootstrap và EDA.
- Huấn luyện và đánh giá LightGBM/CQR.
- Đạt các tiêu chí MAE và độ phủ dự báo.
- Hoàn thiện dashboard hai trang và kiểm thử khả năng tiếp cận.
- Tái lập toàn bộ quy trình chỉ bằng một lệnh.
- Xuất báo cáo nghiệm thu tự động.

Các mục này cần được chuyển thành checklist kiểm thử và chỉ đánh dấu hoàn thành khi có mã, log, kết quả hoặc bằng chứng tương ứng.

### 10.3. Hạn chế cần công khai

- Dữ liệu quan trắc có thể không đồng đều giữa các trạm và giai đoạn.
- Dữ liệu thiếu hoặc thay đổi thiết bị/quy trình đo có thể ảnh hưởng tính so sánh.
- Dữ liệu mô hình CAMS có độ phân giải và sai số riêng, không thay thế quan trắc tại chỗ.
- Quan hệ khí tượng–PM₂.₅ trong phân tích quan sát không tự chứng minh quan hệ nhân quả.
- Hiệu năng dự báo có thể thay đổi theo trạm, mùa và giai đoạn.
- Khoảng dự báo được hiệu chỉnh trên dữ liệu quá khứ không bảo đảm độ phủ tuyệt đối trong mọi điều kiện tương lai.

### 10.4. Hướng phát triển

1. Hoàn thiện pipeline tải dữ liệu và kiểm tra toàn vẹn.
2. Viết kiểm thử cho các quy tắc làm sạch, múi giờ, dữ liệu thiếu và ghép không gian.
3. Xây dựng đánh giá dự báo theo thời gian, tách biệt theo từng trạm.
4. Kiểm tra độ ổn định của khoảng dự báo theo mùa và giai đoạn.
5. Hoàn thiện hai dashboard theo nhu cầu người dùng.
6. Bổ sung kiểm thử tự động, tài liệu cài đặt và quy trình tái lập.
7. Công bố nhật ký quyết định phân tích và các giới hạn còn tồn tại.

## 11. Tái lập và cách chạy dự án

Mục tiêu thiết kế là tái lập quy trình bằng **một lệnh duy nhất** sau khi môi trường đã được cài đặt và cấu hình. Tuy nhiên, repository hiện chưa có mã nguồn hoặc tệp cấu hình chạy để xác nhận lệnh thực tế. Vì vậy, **không nên chạy một lệnh giả định**.

Khi triển khai, hướng dẫn chạy cần cung cấp đầy đủ:

1. Phiên bản Python và hệ điều hành đã kiểm thử.
2. Cách tạo môi trường ảo.
3. Cách cài đặt dependencies.
4. Cấu hình nguồn dữ liệu và biến môi trường (nếu có).
5. Lệnh chạy pipeline.
6. Vị trí lưu dữ liệu đầu ra và báo cáo.
7. Cách chạy kiểm thử và cách xác minh kết quả.

Ví dụ tạo môi trường Python (chỉ là bước chuẩn bị phổ biến, chưa phải lệnh chạy pipeline đã xác minh):

~~~bash
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Cài dependencies khi repository đã có requirements.txt
python -m pip install -r requirements.txt
~~~

Sau khi mã nguồn được đưa lên repository, phần này cần được cập nhật bằng lệnh chạy chính xác, log đầu ra mẫu và tiêu chí xác nhận chạy thành công.

## 12. Cấu trúc repository dự kiến

Cấu trúc dưới đây là đề xuất tổ chức mã nguồn theo luồng xử lý; **không phải danh sách file đã được xác nhận đang tồn tại**.

~~~text
Data-Visualization/
├── README.md
├── requirements.txt
├── config/                 # Cấu hình pipeline và ngưỡng
├── data/
│   ├── raw/                # Dữ liệu nguồn, không chỉnh sửa
│   ├── interim/            # Dữ liệu trung gian
│   └── processed/          # Dữ liệu đã xử lý
├── src/
│   ├── download/           # Tải dữ liệu nguồn
│   ├── integrity.py        # Kiểm tra toàn vẹn
│   ├── quality_report.py   # Báo cáo chất lượng
│   ├── clean.py            # Làm sạch và chuẩn hóa
│   ├── missing.py          # Phân tích dữ liệu thiếu
│   ├── eda.py              # Phân tích khám phá
│   ├── uncertainty.py      # Ước lượng bất định
│   └── model.py            # Mô hình dự báo
├── dashboard/
│   ├── app.py
│   ├── dash_data.py
│   ├── dash_figs.py
│   └── accessibility.py
├── reports/                # Báo cáo và hình kết quả
├── tests/                  # Kiểm thử tự động
└── docs/                   # Tài liệu thiết kế và quyết định
~~~

Dữ liệu thô lớn không nhất thiết phải đưa trực tiếp lên GitHub. Có thể cung cấp script tải, hướng dẫn nguồn dữ liệu, checksum và quy trình tái tạo dữ liệu; cần tuân thủ điều khoản của từng nhà cung cấp.

## 13. Thuật ngữ

| Thuật ngữ | Ý nghĩa |
|---|---|
| PM₂.₅ | Bụi mịn có đường kính khí động học không quá 2,5 µm |
| OpenAQ | Nền tảng dữ liệu chất lượng không khí công khai |
| CAMS | Copernicus Atmosphere Monitoring Service |
| EDA | Exploratory Data Analysis — phân tích dữ liệu khám phá |
| D+1 | Ngày tiếp theo so với ngày dữ liệu đầu vào |
| MAE | Mean Absolute Error — sai số tuyệt đối trung bình |
| Persistence | Phương pháp dự báo cơ sở dựa trên giá trị gần nhất/quy tắc duy trì |
| LightGBM | Thư viện gradient boosting dựa trên cây quyết định |
| CQR | Conformalized Quantile Regression — hiệu chỉnh khoảng dự báo dựa trên phân vị |
| KTC | Khoảng tin cậy |
| Khoảng dự báo | Khoảng được xây dựng để bao phủ giá trị tương lai với mức danh nghĩa xác định |
| Bootstrap khối | Lấy mẫu lại theo các khối nhằm xét đến cấu trúc phụ thuộc theo thời gian |
| UTC+7 | Múi giờ Việt Nam |

## 14. Nguồn tham khảo

- [OpenAQ](https://openaq.org/) — nền tảng và dữ liệu quan trắc chất lượng không khí.
- [Open-Meteo](https://open-meteo.com/) — tài liệu API thời tiết.
- [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api) — tài liệu dữ liệu chất lượng không khí/CAMS.
- [Natural Earth](https://www.naturalearthdata.com/) — dữ liệu địa lý nền.
- [World Health Organization — Air pollution](https://www.who.int/health-topics/air-pollution) — thông tin sức khỏe về ô nhiễm không khí.
- [LightGBM documentation](https://lightgbm.readthedocs.io/) — tài liệu mô hình LightGBM.
- [Copernicus Atmosphere Monitoring Service](https://atmosphere.copernicus.eu/) — thông tin về dịch vụ CAMS.

Khi hoàn thiện báo cáo khoa học, cần bổ sung trích dẫn cụ thể cho phiên bản dữ liệu, tài liệu phương pháp, QCVN và hướng dẫn WHO được sử dụng, bao gồm ngày truy cập hoặc phiên bản khi thích hợp.

---

## Nguyên tắc kết luận

Dự án hướng tới một hệ thống không chỉ tạo ra biểu đồ đẹp hoặc dự báo có sai số thấp, mà còn giúp người dùng hiểu **số liệu đến từ đâu, đã được xử lý như thế nào, đáng tin cậy đến mức nào và còn giới hạn gì**.

**Minh bạch dữ liệu — Tái lập quy trình — Định lượng bất định — Trực quan hóa có trách nhiệm.**
