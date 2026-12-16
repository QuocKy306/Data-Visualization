# Kiến trúc hệ thống — PM₂.₅ Việt Nam

> Tài liệu này mô tả kiến trúc dựa trên các tệp đang có trong nhánh `main` của repository. Những điểm chưa thể xác nhận từ mã nguồn được ghi rõ là **chưa xác minh**; không xem sơ đồ kiến trúc là bằng chứng rằng mọi bước đã chạy thành công.

- Repository: [QuocKy306/Data-Visualization](https://github.com/QuocKy306/Data-Visualization)
- Phạm vi: thu thập dữ liệu, kiểm tra chất lượng, chuẩn hóa, phân tích, dự báo, dashboard và đóng gói báo cáo.
- Các thư mục mã nguồn quan sát được: `Source/` và `App/`.

## 1. Tổng quan kiến trúc

Hệ thống có hai nhánh chính:

1. **Nhánh xử lý và phân tích bằng Python**: tải dữ liệu nguồn, kiểm tra toàn vẹn, đánh giá chất lượng, làm sạch, phân tích dữ liệu thiếu, EDA, dự báo và tạo dữ liệu/biểu đồ cho báo cáo.
2. **Nhánh trình bày dashboard web tĩnh**: đọc dữ liệu đã được chuẩn bị sẵn trong `App/data.js`, thực hiện một phần logic hiển thị ở trình duyệt và vẽ biểu đồ bằng Plotly.

Nguyên tắc kiến trúc là dữ liệu đi từ nguồn đến kết quả theo một chiều. Dashboard không phải nơi làm sạch dữ liệu thô hay huấn luyện mô hình; nó trình bày các kết quả đã được chuẩn bị trước.

~~~mermaid
flowchart TD
    A["OpenAQ archive"] --> D["download_openaq.py"]
    B["Open-Meteo Weather"] --> E["download_openmeteo.py"]
    C["Open-Meteo Air Quality / CAMS"] --> E
    N["Natural Earth"] --> F["download_basemap.py"]

    D --> R["data/raw/"]
    E --> R
    F --> R

    R --> G["integrity.py"]
    G --> H["quality_report.py"]
    H --> I["clean.py"]
    I --> P["data/processed/"]

    P --> J["missing.py"]
    P --> K["eda.py"]
    P --> L["model.py"]
    P --> M["dash_data.py"]
    J --> O["Báo cáo / số liệu"]
    K --> O
    L --> O
    M --> Q["dash_figs.py"]
    Q --> O

    M --> W["build_web.py"]
    W --> X["App/data.js"]
    X --> Y["App/app.js + App/index.html"]
    Y --> Z["Dashboard trên trình duyệt"]

    O --> T["reports/ và figures/"]
    T --> U["Báo cáo, slide, tài liệu nghiệm thu"]
~~~

Sơ đồ mô tả các quan hệ chức năng được thể hiện qua mã nguồn. Nó không hàm ý rằng tất cả dữ liệu đầu vào luôn sẵn có hoặc mọi bước đều hoàn tất trên mọi máy.

## 2. Cấu trúc repository quan sát được

Cây dưới đây rút gọn các tệp quan trọng đã được quan sát trong GitHub:

~~~text
Data-Visualization/
├── README.md
├── App/
│   ├── index.html
│   ├── app.js
│   ├── data.js
│   └── vendor/
├── Source/
│   ├── __init__.py
│   ├── config.py
│   ├── download_openaq.py
│   ├── download_openmeteo.py
│   ├── download_basemap.py
│   ├── integrity.py
│   ├── quality_report.py
│   ├── clean.py
│   ├── data_dictionary.py
│   ├── missing.py
│   ├── eda.py
│   ├── uncertainty.py
│   ├── model.py
│   ├── dash_data.py
│   ├── dash_figs.py
│   ├── accessibility.py
│   ├── style.py
│   ├── gd2_numbers.py
│   ├── gd5_numbers.py
│   ├── requirements_check.py
│   ├── run_all.py
│   ├── build_web.py
│   ├── build_notebooks.py
│   ├── report_gd3.py
│   ├── report_gd4.py
│   ├── build_final_docx.js
│   ├── build_midterm_docx.js
│   ├── build_midterm_pptx.js
│   └── vendor/
├── App.zip
├── Report.pdf
└── Slide.pptx
~~~

Các thư mục sinh ra trong quá trình chạy được mã nguồn tham chiếu gồm:

| Thư mục | Vai trò |
|---|---|
| `data/raw/` | Dữ liệu tải về và phản hồi nguồn; được giữ nguyên |
| `data/processed/` | Dữ liệu chuẩn hóa, bảng kết quả, dự báo và JSON phục vụ các bước sau |
| `data/data_dictionary/` | Từ điển biến dữ liệu |
| `figures/` | Hình phân tích, đánh giá mô hình và dashboard |
| `reports/` | Báo cáo, nhật ký, kết quả kiểm tra và tài liệu sinh tự động |
| `notebooks/` | Notebook được tạo để xem xét/phân tích |
| `web/` | Dữ liệu và tài nguyên cho bản web được tạo bởi pipeline |
| `dist/` | Các gói phát hành được tạo bởi script đóng gói |

**Lưu ý:** không phải mọi thư mục đầu ra nêu trên đều xuất hiện ở danh sách gốc của repository tại thời điểm kiểm tra. Một số là đường dẫn được mã nguồn tạo hoặc sử dụng khi chạy.

## 3. Cấu hình tập trung — `config.py`

`config.py` là nơi tập trung cấu hình dùng chung cho pipeline. Những thành phần quan trọng quan sát được:

- Đường dẫn gốc dự án và các vùng dữ liệu: `ROOT`, `RAW`, `PROCESSED`, `FIGURES`, `REPORTS`.
- Múi giờ phân tích: `Asia/Ho_Chi_Minh`.
- Seed ngẫu nhiên: `SEED = 42`.
- Cấu hình các trạm OpenAQ và vai trò trạm.
- Ngưỡng sàng lọc trạm C1–C3.
- URL và danh sách biến khí tượng/CAMS từ Open-Meteo.
- Danh sách 34 đơn vị hành chính cấp tỉnh được cấu hình trong dự án.
- Các hằng số về thời gian, nội suy và ngưỡng tham chiếu được các module khác sử dụng.

### 3.1. Vai trò trạm cần đọc đúng

Cấu hình hiện phân biệt ba vai trò:

| Mã trạm | Vai trò | Ý nghĩa và giới hạn được ghi trong cấu hình |
|---|---|---|
| `2161292` | `primary` | Trạm đánh giá dự báo chính theo hồi cứu; cấu hình ghi chú trượt C3 do dữ liệu thưa từ 12/2025 |
| `4946812` | `demo` | Trạm trình diễn dự báo hiện hành; cấu hình nêu rõ các caveat về C1/C2, loại thiết bị và cỡ mẫu |
| `7441` | `descriptive` | Trạm phân tích mô tả lịch sử 2016–2025; dữ liệu kết thúc ngày 09/04/2025 theo cấu hình |

Các vai trò này không thể thay thế cho nhau. Đặc biệt, kết quả dự báo ở trạm demo không được trình bày như một đánh giá hiệu năng độc lập có độ tin cậy tương đương trạm primary.

## 4. Tầng thu thập dữ liệu

### 4.1. OpenAQ — `download_openaq.py`

Module này tải các tệp CSV nén từ kho lưu trữ OpenAQ trên AWS S3.

Luồng chính:

1. Liệt kê object theo mã trạm bằng S3 ListObjectsV2.
2. Đọc thông tin object như key, kích thước, ETag và thời điểm cập nhật.
3. Tải các tệp CSV nén về vùng `data/raw/openaq/`.
4. Ghi manifest theo trạm, gồm thông tin object, SHA-256 và thời điểm tải.
5. Nếu manifest đã tồn tại và ETag không đổi, có thể giữ lại bản tải trước đó.

Các chế độ được mô tả trong module:

~~~bash
python -m src.download_openaq
python -m src.download_openaq --dry-run
python -m src.download_openaq --loc 7441
~~~

`--dry-run` chỉ liệt kê đối tượng dự kiến, không tải dữ liệu. Tệp tải về là dữ liệu nguồn; không sửa nội dung gốc trong bước thu thập.

### 4.2. Open-Meteo — `download_openmeteo.py`

Module này đảm nhiệm ba nhóm công việc:

- Geocoding các điểm/tỉnh lỵ để lấy tọa độ từ dịch vụ địa lý.
- Tải dữ liệu thời tiết lịch sử.
- Tải dữ liệu chất lượng không khí CAMS.

Theo chú thích mã nguồn, yêu cầu API dùng `timezone=GMT`; phản hồi JSON gốc được lưu nén trong `data/raw/openmeteo/`. Việc chuyển thời gian sang UTC+7 được thực hiện ở bước xử lý sau, thay vì thay đổi timestamp nguồn ngay khi tải.

Các lệnh được mô tả trong module:

~~~bash
python -m src.download_openmeteo geocode
python -m src.download_openmeteo weather
python -m src.download_openmeteo cams
~~~

**Phân biệt nguồn:** dữ liệu thời tiết lịch sử/tái phân tích và PM₂.₅ CAMS là hai nhóm khác nhau. CAMS là dữ liệu mô hình, không phải phép đo tại trạm.

### 4.3. Natural Earth — `download_basemap.py`

Module tải hoặc kiểm tra dữ liệu bản đồ nền dùng cho trực quan hóa không gian. Bản đồ nền là dữ liệu địa lý tham chiếu, không phải dữ liệu đo chất lượng không khí.

## 5. Tầng toàn vẹn và chất lượng dữ liệu

### 5.1. `integrity.py` — kiểm tra tính toàn vẹn

Module kiểm tra các tệp trong `data/raw/` so với thông tin checksum tham chiếu. Bộ điều phối gọi kiểm tra trước và sau quá trình tái lập.

Mục đích:

- Phát hiện dữ liệu nguồn bị thay đổi ngoài dự kiến.
- Bảo vệ nguyên tắc không sửa dữ liệu thô trong pipeline.
- Tạo bằng chứng kỹ thuật về tính nhất quán của tệp.

SHA-256 chỉ kiểm tra tính toàn vẹn byte của tệp so với checksum tham chiếu; nó không xác nhận tính đúng đắn của phép đo hoặc độ chính xác khoa học của nguồn.

### 5.2. `quality_report.py` — kiểm tra chất lượng và sàng lọc trạm

Module thực hiện báo cáo chất lượng OpenAQ, sử dụng các tiêu chí sàng lọc được định nghĩa trong cấu hình. Trong bộ điều phối, module được gọi để:

- Lập báo cáo chất lượng cho các trạm.
- Tạo báo cáo sàng lọc riêng cho các mã trạm được chỉ định.
- Cung cấp thông tin đầu vào cho quyết định sử dụng hoặc loại trạm.

Các tiêu chí C1–C3 được cấu hình tập trung, gồm số cặp quan sát tối thiểu, số ngày tối thiểu trong tháng và tỷ lệ dữ liệu gần đây tối thiểu trong cửa sổ thời gian. Ngưỡng không nên bị thay đổi tùy tiện sau khi xem kết quả; mọi thay đổi phải được ghi lại và giải thích.

## 6. Tầng chuẩn hóa và dữ liệu dẫn xuất

### 6.1. `clean.py` — làm sạch dữ liệu

Module tạo dữ liệu đã xử lý từ dữ liệu nguồn. Phần mô tả mã nguồn cho biết mục tiêu là ghi vào `data/processed/` và không chỉnh sửa `data/raw/`.

Các trách nhiệm chính thể hiện qua cấu trúc module:

- Đọc dữ liệu OpenAQ và chuyển thành chuỗi quan trắc theo giờ.
- Xử lý mã thiếu và giá trị ngoại lệ theo quy tắc đã định nghĩa.
- Nội suy các khoảng trống ngắn theo giới hạn cấu hình.
- Tổng hợp dữ liệu theo ngày.
- Bổ sung biến lịch như năm, tháng, mùa và thứ trong tuần.
- Đọc các bảng thời tiết và CAMS đã tải.
- Tạo các bảng dữ liệu phục vụ phân tích và dự báo.

Các hàm chính gồm `station_hourly`, `daily_from_hourly`, `interp_short`, `weather_tables` và `cams_tables`.

### 6.2. `data_dictionary.py` — từ điển dữ liệu

Module mô tả nguồn, tên biến, kiểu thang đo, đơn vị và ý nghĩa biến. Từ điển được ghi ra `data/data_dictionary/`.

Từ điển giúp người đọc phân biệt:

- Biến định danh (mã trạm, mã cảm biến, tỉnh).
- Biến thời gian.
- Biến không gian (vĩ độ, kinh độ).
- Biến đo lường (PM₂.₅, nhiệt độ, độ ẩm, gió...).
- Biến thuộc dữ liệu mô hình CAMS.

Đơn vị được lấy từ tệp dữ liệu khi có thể. Nếu chưa có tệp nguồn để xác định, module có thể ghi trạng thái chưa xác định thay vì tự suy đoán.

## 7. Tầng phân tích dữ liệu

### 7.1. `missing.py` — phân tích dữ liệu thiếu

Module chuyên trách đánh giá dữ liệu thiếu và phương án xử lý. Kết quả được dùng để mô tả mức thiếu, đánh giá quy tắc nội suy và kiểm tra độ nhạy của phân tích với dữ liệu bị khuyết.

Khi diễn giải kết quả, cần phân biệt rõ:

- Giá trị thiếu trong dữ liệu nguồn.
- Giá trị được nội suy.
- Giá trị bị loại khỏi một phép tổng hợp do không đủ điều kiện.
- Dữ liệu được che giả để đánh giá khả năng phục hồi.

Không được trình bày giá trị nội suy như số đo thực tế.

### 7.2. `eda.py` — phân tích khám phá

Module thực hiện phân tích khám phá PM₂.₅ và các biến liên quan. Bộ điều phối gọi module này sau bước làm sạch và phân tích dữ liệu thiếu.

Các nhóm kết quả được định hướng gồm phân phối, chuỗi thời gian, khác biệt theo mùa/thời gian, tương quan và phân tích không gian CAMS. Các kết quả liên hệ khí tượng phải được diễn giải là liên hệ thống kê, không phải kết luận nhân quả.

### 7.3. `uncertainty.py` — ước lượng bất định

Module cung cấp hàm bootstrap theo khối thời gian, được sử dụng trong các phần đánh giá thống kê và dự báo.

Bootstrap khối được lựa chọn nhằm tránh xem các quan sát thời gian liên tiếp như các mẫu hoàn toàn độc lập. Tài liệu kết quả nên ghi rõ thống kê được bootstrap, cách xác định độ dài khối, số lần lặp và cách lấy phân vị để tạo khoảng.

## 8. Tầng mô hình dự báo — `model.py`

Module dự báo được xây dựng cho PM₂.₅ trung bình ngày tiếp theo, với đánh giá theo thời gian và phân biệt trạm.

### 8.1. Đặc trưng và thời điểm phát hành

Các hằng số quan sát trong mã gồm:

- Giờ phát hành dự báo: 20:00 ngày D.
- Giờ cuối cùng được dùng: khoảng 19:00–20:00 ngày D.
- Các phân vị mô hình: 0.025, 0.1, 0.5, 0.9, 0.975.
- Cửa sổ bước đánh giá rolling-origin: 7 ngày.
- Số ngày huấn luyện tối thiểu được cấu hình khác nhau theo trạm.

Mã có hàm `build_features` để tạo đặc trưng từ chuỗi PM₂.₅, dữ liệu khí tượng và dữ liệu ngày. Khi kiểm toán mô hình cần xác nhận từng đặc trưng chỉ sử dụng thông tin có sẵn tại thời điểm phát hành, tránh rò rỉ dữ liệu tương lai.

### 8.2. Huấn luyện và đánh giá

Các hàm chính được khai báo trong module:

- `station_frame`: chuẩn bị dữ liệu theo trạm.
- `_fit_predict`: huấn luyện và dự báo theo cấu hình phân vị.
- `rolling_origin`: đánh giá cuốn chiếu theo thời gian.
- `metrics`: tính các chỉ số đánh giá.
- `final_forecast`: tạo dự báo cuối cùng.
- `importance`: tổng hợp mức độ quan trọng của đặc trưng.

Mã định nghĩa các cặp phân vị cho khoảng danh nghĩa 80% và 95%:

| Mức danh nghĩa | Cặp phân vị |
|---|---|
| 80% | 0.1 và 0.9 |
| 95% | 0.025 và 0.975 |

### 8.3. CQR và giới hạn diễn giải

Hàm `cqr_adjust` thực hiện hiệu chỉnh khoảng dự báo theo hướng Conformalized Quantile Regression. Cần đánh giá độ phủ thực tế và độ rộng khoảng trên tập kiểm tra theo thời gian; không được suy ra rằng mức bao phủ danh nghĩa luôn được đảm bảo trong mọi điều kiện dữ liệu.

### 8.4. Vai trò trạm trong đánh giá

Mã cấu hình vai trò trạm trong `config.py` và các biến thể mô hình trong `model.py`. Kết quả phải giữ tách biệt theo trạm. Với trạm demo, caveat về dữ liệu và thiết bị phải được hiển thị cùng kết quả; không dùng kết quả demo thay cho kết luận đánh giá chính.

## 9. Tầng dữ liệu và biểu đồ dashboard

### 9.1. `dash_data.py` — lớp dữ liệu và logic nghiệp vụ

Module này đọc dữ liệu từ `data/processed/` và tính toán các đại lượng mà dashboard cần. Mã nguồn nêu rõ các nhóm trạm:

- Trạm mô tả cho US1: `7441`, `2161292`.
- Trạm dự báo cho US2: `2161292`, `4946812`.

Các hàm chính bao gồm:

- Nạp dữ liệu ngày, giờ, CAMS và kết quả mô hình.
- Tạo các chỉ số theo trạm, năm, mùa và ngưỡng.
- Xếp hạng CAMS theo tỉnh và tổng hợp theo vùng.
- Tạo bảng nhiệt, thống kê mùa và dữ liệu bản đồ.
- Đọc kết quả rolling forecast, độ phủ và sai số theo tháng.
- Tạo thẻ dự báo, chuỗi giờ gần nhất và hồ sơ biến động theo giờ.
- Tính mức khuyến nghị theo quy tắc hiển thị của đồ án.

Nhãn `CAMS – dữ liệu mô hình, không phải số đo` được định nghĩa trong module để giữ sự phân biệt nguồn dữ liệu.

### 9.2. `dash_figs.py` — lớp tạo biểu đồ

Module dùng Plotly Graph Objects để tạo các hình cho dashboard Python. Các hàm biểu đồ chính được khai báo:

- `fig_map`: bản đồ.
- `fig_rank`: xếp hạng.
- `fig_heatmap`: lịch nhiệt.
- `fig_violin`: phân phối.
- `fig_forecast`: dự báo.
- `fig_last_hours`: diễn biến gần nhất.
- `fig_profile`: hồ sơ theo giờ.
- `fig_monthly_errors`: sai số theo tháng.
- `fig_coverage`: độ phủ khoảng dự báo.

### 9.3. `accessibility.py` và `style.py`

Hai module hỗ trợ quy chuẩn hình ảnh:

- `style.py` định nghĩa màu, màu theo mức và hàm HSL dùng chung.
- `accessibility.py` tạo/kiểm tra các phiên bản mô phỏng thang xám và các dạng khiếm khuyết nhận biết màu.

Mô phỏng bằng thuật toán không tương đương thử nghiệm khả năng sử dụng với người dùng thực tế. Báo cáo cần nêu đúng phạm vi kiểm tra.

## 10. Dashboard web tĩnh — thư mục `App/`

Dashboard web hiện có ba tệp quan trọng:

| Tệp | Vai trò |
|---|---|
| `App/index.html` | Khung giao diện, điều hướng, bố cục và các vùng biểu đồ |
| `App/app.js` | Logic lọc/tính toán phía trình duyệt và vẽ biểu đồ |
| `App/data.js` | Dữ liệu JavaScript được sinh tự động từ dữ liệu đã xử lý |

### 10.1. Cách dữ liệu đến trình duyệt

`App/data.js` có chú thích cho biết tệp được sinh tự động bởi `build_web.py` từ `data/processed`; không nên sửa tay vì thay đổi có thể bị ghi đè ở lần build kế tiếp.

`App/app.js` đọc đối tượng dữ liệu `PM25`, cung cấp lớp logic `PM25Logic`, sau đó dùng Plotly để hiển thị. Chú thích trong mã nêu logic này được chuyển từ lớp dữ liệu Python và có kiểm thử đối chiếu bằng `tests/test_web_logic.py`; sự tồn tại và kết quả chạy của bộ kiểm thử cần được kiểm tra ở môi trường triển khai tương ứng.

### 10.2. Các khu vực giao diện

HTML hiện thể hiện ba mục điều hướng:

1. **Quản lý môi trường** — so sánh theo năm, mùa, ngưỡng, nguồn dữ liệu; bản đồ, xếp hạng và thống kê.
2. **Y tế trường học** — trình bày diễn biến và dự báo ngắn hạn.
3. **Dữ liệu và phương pháp** — giải thích nguồn, phương pháp và giới hạn.

Đây là ba khu vực điều hướng trong giao diện, dù hai User Story chính vẫn là quản lý môi trường và y tế trường học.

### 10.3. Dashboard không phải hệ thống thời gian thực

Metadata trong `App/index.html` ghi rõ dữ liệu là **dữ liệu tĩnh, không phải thời gian thực**. Vì vậy:

- Dashboard hiển thị bản dữ liệu được build gần nhất.
- Muốn cập nhật dữ liệu phải chạy lại các bước thu thập/xử lý phù hợp và build lại dữ liệu web.
- Không được mô tả giao diện như một luồng giám sát trực tiếp hoặc cảnh báo thời gian thực.

## 11. Báo cáo, kiểm tra nghiệm thu và đóng gói

### 11.1. Báo cáo theo giai đoạn

Các module báo cáo được quan sát gồm `report_gd3.py`, `report_gd4.py`, `gd2_numbers.py`, `gd5_numbers.py` và các script tạo DOCX/PPTX.

Vai trò tổng quát:

- Gom số liệu đã xử lý thành cấu trúc có thể dùng cho báo cáo.
- Tạo hình và báo cáo phân tích.
- Tạo báo cáo dashboard và khả năng tiếp cận.
- Tạo tài liệu thuyết minh/slide.
- Kiểm tra mức đáp ứng yêu cầu của đồ án.

### 11.2. `requirements_check.py`

Module này đọc kết quả tổng hợp trong `data/processed/`, kiểm tra sự tồn tại của các đầu ra, kiểm tra một số điều kiện và tạo bảng đối chiếu yêu cầu.

Một mục trong bảng đối chiếu có thể là đạt, chưa đạt hoặc đạt một phần. Sự tồn tại của tệp không tự động chứng minh nội dung khoa học trong tệp là đúng; các kiểm tra số học và kiểm thử liên quan vẫn cần được xem xét.

### 11.3. `run_all.py` — bộ điều phối

Bộ điều phối định nghĩa thứ tự các bước chạy lại dự án. Luồng được khai báo bao gồm:

1. Kiểm tra toàn vẹn dữ liệu thô trước khi chạy.
2. Báo cáo chất lượng và sàng lọc trạm.
3. Tạo từ điển dữ liệu thô.
4. Tạo hình/số liệu và tài liệu giai đoạn giữa kỳ.
5. Kiểm tra bản đồ nền.
6. Làm sạch dữ liệu.
7. Phân tích dữ liệu thiếu.
8. EDA.
9. Mô hình dự báo.
10. Báo cáo giai đoạn 3 và notebook.
11. Chụp ảnh dashboard nếu có Chrome.
12. Kiểm tra khả năng tiếp cận.
13. Báo cáo dashboard và build dữ liệu web.
14. Tạo hình bổ sung.
15. Chạy pytest.
16. Kiểm tra lại tính toàn vẹn dữ liệu thô.
17. Gom số liệu cuối kỳ và tạo câu hỏi bảo vệ.
18. Chạy các bước đối chiếu yêu cầu, tạo DOCX và LaTeX nếu các thành phần liên quan có sẵn.

Bộ điều phối dừng khi một bước bắt buộc thất bại, ghi thời gian và trạng thái bước vào nhật ký. Nó cũng tạo fingerprint SHA-256 cho một tập đầu ra khoa học để so sánh lần chạy.

**Lưu ý về tùy chọn `--clean`:** phần mô tả của `run_all.py` cho biết tùy chọn này xóa các kết quả sinh tự động trong `data/processed`, `figures` và báo cáo trước khi dựng lại. Chỉ sử dụng sau khi đã hiểu phạm vi xóa và bảo đảm dữ liệu nguồn cần thiết còn nguyên.

### 11.4. `package_release.py`

Module đóng gói các thành phần mã nguồn và dữ liệu thành các gói phát hành. Mã nguồn phân biệt gói mã nguồn và gói dữ liệu, có tạo checksum cho nội dung gói. Đây là bước đóng gói phân phối, không thay thế kiểm thử tái lập.

## 12. Hợp đồng dữ liệu giữa các tầng

Bảng sau mô tả hợp đồng ở mức kiến trúc. Tên tệp cụ thể có thể thay đổi theo cấu hình hoặc lần chạy; hãy ưu tiên manifest, từ điển dữ liệu và log thực tế.

| Tầng | Đầu vào | Đầu ra | Điều kiện quan trọng |
|---|---|---|---|
| Thu thập | API/kho dữ liệu công khai | Tệp gốc trong `data/raw/`, manifest | Lưu phản hồi nguồn; ghi nguồn và thời điểm tải |
| Toàn vẹn | Tệp raw và checksum tham chiếu | Trạng thái kiểm tra | Không thay đổi raw |
| Chất lượng | Raw OpenAQ | Báo cáo chất lượng và sàng lọc | Tiêu chí được cấu hình trước và có giải thích |
| Làm sạch | Raw và cấu hình | Bảng trong `data/processed/` | Ghi cờ chất lượng; không giả dạng nội suy thành quan trắc |
| Phân tích | Processed | Bảng, JSON, hình, báo cáo | Ghi số mẫu, thời gian, trạm và phương pháp |
| Mô hình | Dữ liệu theo trạm và thời gian | Dự báo, metrics, khoảng dự báo | Tránh leakage; đánh giá theo thời gian và theo trạm |
| Dashboard | Processed và kết quả mô hình | Data layer, figures, JSON/web data | Nhãn nguồn, thời điểm cập nhật, caveat |
| Web build | Dữ liệu dashboard đã chuẩn bị | `App/data.js` | Sinh tự động; không sửa tay |
| Nghiệm thu | Đầu ra và tests | Bảng đối chiếu, nhật ký | Không coi sự tồn tại file là bằng chứng duy nhất |

## 13. Các ranh giới cần giữ nghiêm ngặt

### 13.1. Raw và processed

- `data/raw/` là bản lưu dữ liệu nguồn.
- `data/processed/` là dữ liệu đã biến đổi.
- Mọi làm sạch, nội suy, ghép dữ liệu và tổng hợp phải được thực hiện trên dữ liệu dẫn xuất.
- Kiểm tra toàn vẹn trước/sau giúp phát hiện thay đổi ngoài dự kiến ở raw.

### 13.2. Quan trắc và mô hình

- OpenAQ: dữ liệu quan trắc theo trạm.
- Open-Meteo weather: dữ liệu khí tượng theo nguồn và phương pháp cung cấp.
- CAMS: dữ liệu chất lượng không khí từ mô hình.
- Không gộp các nguồn này thành một chuỗi đo duy nhất mà không giữ nhãn nguồn.

### 13.3. Trạm chính và trạm demo

- Báo cáo hiệu năng chính phải gắn với trạm primary và thiết kế hồi cứu đã định.
- Trạm demo chỉ phục vụ minh họa hiện hành theo caveat cấu hình.
- Không gộp sai số giữa trạm.
- Mọi số liệu nhỏ mẫu hoặc có vấn đề chất lượng phải được chú thích.

### 13.4. Dự báo điểm và khoảng dự báo

- Dự báo điểm mô tả một giá trị trung tâm.
- Khoảng dự báo thể hiện bất định và cần đánh giá độ phủ/độ rộng.
- Ngưỡng tham chiếu phải khớp với khoảng thời gian trung bình và đơn vị của đại lượng được so sánh.

## 14. Cách tái lập và vấn đề namespace cần xử lý

### 14.1. Lệnh được mã nguồn ghi nhận

Các module và bộ điều phối mô tả cách chạy theo dạng:

~~~bash
python -m src.run_all
python -m src.run_all --clean
~~~

Các module con cũng dùng namespace `src.*`, ví dụ `python -m src.clean` và `python -m src.model`.

### 14.2. Sai khác cấu trúc đang thấy trên GitHub

Trong snapshot nhánh `main` được kiểm tra khi viết tài liệu:

- Thư mục mã nguồn được liệt kê là `Source/`.
- Các module Python bên trong import lẫn nhau bằng `from src...`.
- `run_all.py`, `package_release.py` và tài liệu trong mã tham chiếu đường dẫn `src/`, `tests/`, `web/`, `app.py`, `requirements.txt`.
- Danh sách root quan sát được có `App/`, `Source/`, `App.zip`, `Report.pdf`, `Slide.pptx`; không thấy `src/`, `tests/`, `web/`, `app.py` hoặc `requirements.txt` ở root trong lần kiểm tra này.

Đây là **điểm không nhất quán giữa cấu trúc repository hiển thị và namespace/đường dẫn mà mã điều phối mong đợi**. Do đó, không thể kết luận các lệnh `python -m src.run_all` chạy trực tiếp thành công từ snapshot GitHub hiện tại chỉ dựa trên README hoặc docstring.

Trước khi công bố hướng dẫn chạy một lệnh, cần chọn và thực hiện một phương án nhất quán:

1. Chuẩn hóa tên thư mục mã nguồn thành `src/` và bảo đảm các tệp được đặt đúng vị trí; hoặc
2. Giữ `Source/` nhưng cập nhật toàn bộ import, module invocation, đường dẫn đóng gói và kiểm thử cho nhất quán; hoặc
3. Tạo cấu hình package/install rõ ràng để namespace `src` được cung cấp đúng cách.

Sau đó cần chạy trên một môi trường sạch và lưu log. Không nên khắc phục bằng cách chỉ đổi tên một thư mục mà không kiểm tra toàn bộ đường dẫn và lệnh gọi module.

### 14.3. Checklist tái lập tối thiểu

- [ ] Cấu trúc package và namespace Python nhất quán.
- [ ] Có tệp dependency và phiên bản môi trường đã kiểm thử.
- [ ] Dữ liệu raw cần thiết đã tải hoặc có hướng dẫn tải đầy đủ.
- [ ] Checksum raw được kiểm tra trước khi xử lý.
- [ ] Chạy pipeline từ đầu trên môi trường sạch.
- [ ] Kiểm thử tự động hoàn tất và lưu kết quả.
- [ ] Checksum raw được kiểm tra lại sau pipeline.
- [ ] Fingerprint các đầu ra khoa học được so sánh với lần chạy tham chiếu.
- [ ] Dashboard web được build lại từ dữ liệu processed.
- [ ] Báo cáo ghi rõ bước bỏ qua, lỗi, giới hạn và dữ liệu chưa có.

## 15. Những điều tài liệu này không khẳng định

Tài liệu kiến trúc không xác nhận rằng:

- Mọi nguồn dữ liệu luôn truy cập được.
- Mọi trạm đều đạt tiêu chí chất lượng.
- Tất cả 34 tỉnh đều có dữ liệu CAMS hợp lệ trong mọi giai đoạn.
- Mô hình luôn tốt hơn persistence.
- Độ phủ 80%/95% luôn đạt mục tiêu ở mọi trạm.
- Dashboard là hệ thống thời gian thực.
- Pipeline đã chạy thành công trên một máy mới chỉ từ repository hiện tại.

Các kết luận đó cần được hỗ trợ bằng dữ liệu, báo cáo chạy, kiểm thử và kết quả có thể tái lập.

## 16. Bản đồ đọc mã nguồn cho người mới

Nếu mới tiếp cận dự án, nên đọc theo thứ tự sau:

1. `README.md` — hiểu mục tiêu, hai User Story và câu hỏi nghiên cứu.
2. `Source/config.py` — hiểu đường dẫn, nguồn dữ liệu, trạm, ngưỡng và cấu hình.
3. `Source/download_openaq.py` và `Source/download_openmeteo.py` — hiểu dữ liệu đến từ đâu.
4. `Source/integrity.py` và `Source/quality_report.py` — hiểu cách bảo vệ và đánh giá dữ liệu.
5. `Source/clean.py` và `Source/data_dictionary.py` — hiểu cách tạo dữ liệu phân tích.
6. `Source/missing.py`, `Source/eda.py`, `Source/uncertainty.py` — hiểu phân tích và bất định.
7. `Source/model.py` — hiểu dự báo D+1 và đánh giá theo thời gian.
8. `Source/dash_data.py`, `Source/dash_figs.py`, `Source/accessibility.py` — hiểu dữ liệu và biểu đồ dashboard.
9. `Source/build_web.py`, `App/data.js`, `App/app.js`, `App/index.html` — hiểu đường đi đến dashboard trình duyệt.
10. `Source/run_all.py`, `Source/requirements_check.py`, `Source/package_release.py` — hiểu điều phối, nghiệm thu và đóng gói.

---

## Tóm tắt

Kiến trúc dự án tách biệt **dữ liệu nguồn**, **dữ liệu đã xử lý**, **phân tích/mô hình**, **lớp dữ liệu trực quan hóa** và **giao diện web**. Thiết kế này hỗ trợ truy nguyên, kiểm tra và tái lập. Điểm kỹ thuật cần ưu tiên xử lý trước khi tuyên bố “chạy một lệnh trên máy mới” là sự không nhất quán giữa thư mục `Source/` đang hiển thị trên GitHub và namespace `src.*` mà các module đang sử dụng.
