// TikTok Viral Growth Suite - Core Logic Engine

document.addEventListener('DOMContentLoaded', () => {
    // Navigation Tabs Initialization
    const tabs = document.querySelectorAll('.tab-btn');
    const sections = document.querySelectorAll('.content-section');

    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            const target = tab.dataset.tab;

            tabs.forEach(t => t.classList.remove('active'));
            sections.forEach(s => s.classList.remove('active'));

            tab.classList.add('active');
            document.getElementById(target).classList.add('active');
        });
    });

    // Mobile Phone Previewer - Real-time Data Binding
    const inputUsername = document.getElementById('input-username');
    const inputDesc = document.getElementById('input-desc');
    const previewUsername = document.getElementById('preview-username');
    const previewDesc = document.getElementById('preview-desc');

    function updatePreview() {
        let username = inputUsername.value.trim();
        if (username) {
            if (!username.startsWith('@')) username = '@' + username;
            previewUsername.textContent = username;
        } else {
            previewUsername.textContent = '@viral_creator';
        }

        let desc = inputDesc.value.trim();
        if (desc) {
            previewDesc.textContent = desc;
        } else {
            previewDesc.textContent = 'Kịch bản triệu view bắt đầu từ đây! Đừng quên thả tim nhé 🚀 #fyp #gaming #affiliate #marketing';
        }
    }

    if (inputUsername && inputDesc) {
        inputUsername.addEventListener('input', updatePreview);
        inputDesc.addEventListener('input', updatePreview);
    }

    // Toggle Safe Zone Overlay
    const checkSafeZone = document.getElementById('toggle-safe-zone');
    const safeZoneOverlay = document.getElementById('safe-zone-overlay');

    if (checkSafeZone && safeZoneOverlay) {
        checkSafeZone.addEventListener('change', () => {
            if (checkSafeZone.checked) {
                safeZoneOverlay.classList.add('visible');
            } else {
                safeZoneOverlay.classList.remove('visible');
            }
        });
    }

    // Dynamic Video Mockup - Play/Pause animation & Like Button interaction
    const fypViewport = document.getElementById('fyp-viewport');
    const likeBtn = document.getElementById('preview-like-btn');
    const likeCountSpan = document.getElementById('preview-like-count');
    let isLiked = false;
    let baseLikes = 284300;

    if (likeBtn && likeCountSpan) {
        likeBtn.addEventListener('click', () => {
            isLiked = !isLiked;
            if (isLiked) {
                likeBtn.style.color = '#FE2C55';
                likeCountSpan.textContent = formatNumber(baseLikes + 1);
            } else {
                likeBtn.style.color = '#ffffff';
                likeCountSpan.textContent = formatNumber(baseLikes);
            }
        });
    }

    function formatNumber(num) {
        if (num >= 1000000) {
            return (num / 1000000).toFixed(1) + 'M';
        }
        if (num >= 1000) {
            return (num / 1000).toFixed(1) + 'K';
        }
        return num;
    }

    // Playbook Accordion Logic
    const timelineHeaders = document.querySelectorAll('.timeline-header');
    timelineHeaders.forEach(header => {
        header.addEventListener('click', () => {
            const item = header.parentElement;
            const body = item.querySelector('.timeline-body');
            const isActive = item.classList.contains('active');

            // Close all items
            document.querySelectorAll('.timeline-item').forEach(i => {
                i.classList.remove('active');
                const b = i.querySelector('.timeline-body');
                if (b) b.style.display = 'none';
            });

            // Toggle current item
            if (!isActive) {
                item.classList.add('active');
                if (body) body.style.display = 'flex';
            }
        });
    });

    // Initialize first timeline item
    const firstTimeline = document.querySelector('.timeline-item');
    if (firstTimeline) {
        firstTimeline.classList.add('active');
        const body = firstTimeline.querySelector('.timeline-body');
        if (body) body.style.display = 'flex';
    }

    // Database of Viral Templates for Niche Script Writing
    const scriptDatabase = {
        affiliate: {
            funny: {
                hook: "Bị lừa mua cái này trên TikTok Shop và đây là cái kết đắng...",
                body: "Mình tưởng mua cái này là phí tiền, ai ngờ dùng thử xong nghiện luôn. Nó giải quyết được đúng cái vấn đề nhức nhối là [Nhập vấn đề], chỉ cần cắm điện rồi bấm nút là xong. Tiết kiệm cả đống thời gian so với làm thủ công.",
                cta: "Để link mua giảm giá 50% ở giỏ hàng góc trái nha, mua ngay kẻo hết hạn!"
            },
            dramatic: {
                hook: "Cảnh báo: Đừng dại dột mua [Tên sản phẩm] nếu bạn không muốn...",
                body: "Không muốn bị bạn bè hỏi xin địa chỉ mua liên tục đâu! Ban đầu mình cũng hoài nghi, nhưng mà chất liệu nó cực kỳ xịn sò, dùng thử 1 tuần mà thấy bền dã man. Mấy shop khác bán đắt gấp đôi mà chất lượng không bằng.",
                cta: "Giỏ hàng có ưu đãi freeship hôm nay thôi, bấm vào đây mua ngay nha!"
            },
            knowledge: {
                hook: "3 sai lầm cực phí tiền khi mua [Tên sản phẩm] mà ít ai nói cho bạn biết...",
                body: "Thứ nhất là ham rẻ mua hàng trôi nổi. Thứ hai là không biết cách tối ưu tính năng của nó. Và đây là chiếc máy chuẩn hãng mình đã test kỹ, có chế độ bảo hành 1 đổi 1 và cực kỳ bền bỉ cho người bận rộn.",
                cta: "Link mua sản phẩm chính hãng mình đã ghim ở giỏ hàng góc trái màn hình."
            },
            story: {
                hook: "Hành trình từ ghét cay ghét đắng món đồ này đến lúc không sống thiếu nó được...",
                body: "Lúc đầu mẹ mình mua về mình còn bảo phí tiền. Nhưng đến hôm lười biếng quá lôi ra dùng thử thì ôi thôi, nó làm sạch sâu và nhanh gấp 5 lần bình thường. Thiết kế nhỏ gọn mang đi du lịch cũng siêu tiện.",
                cta: "Mọi người click góc trái giỏ hàng để nhận mã giảm giá độc quyền nha!"
            }
        },
        knowledge: {
            funny: {
                hook: "Hóa ra bấy lâu nay chúng ta đều làm việc này sai cách mà không hề biết...",
                body: "Nghĩ nó hài hước thật sự, cứ tưởng làm thế là thông minh ai dè phản tác dụng hoàn toàn. Để mình chỉ cho cách sửa đúng cực nhanh: Thay vì làm bước A thì bạn đổi sang làm bước B, sau đó kết hợp với mẹo C này nhé.",
                cta: "Bạn có đang mắc lỗi này không? Comment bên dưới để mình giải đáp thêm!"
            },
            dramatic: {
                hook: "Sự thật tàn nhẫn về việc [Chủ đề] mà không ai dám nói cho bạn nghe...",
                body: "Nhiều người cứ nghĩ chỉ cần chăm chỉ là đủ, nhưng thực tế thuật toán hay cuộc sống vận hành theo cách khác. 90% người thất bại vì họ bỏ qua bước cốt lõi này. Hãy dừng ngay lại và tập trung vào...",
                cta: "Thả tim và follow kênh để không bỏ lỡ những bài học đắt giá tiếp theo!"
            },
            knowledge: {
                hook: "Bí quyết giúp bạn đạt được [Mục tiêu] nhanh gấp 3 lần bằng quy tắc này...",
                body: "Quy tắc này rất đơn giản nhưng cực kỳ hiệu quả. Bước 1: Liệt kê ra 3 thứ quan trọng nhất. Bước 2: Dành 80% thời gian cho việc cốt lõi này. Và bước 3 quan trọng nhất: Sử dụng công cụ này để tự động hóa quy trình.",
                cta: "Lưu video này lại để áp dụng ngay và chia sẻ cho bạn bè cùng biết nhé!"
            },
            story: {
                hook: "Tôi đã thay đổi hoàn toàn cuộc sống của mình chỉ sau khi học được mẹo này...",
                body: "Cách đây 6 tháng, tôi luôn rơi vào trạng thái bế tắc và mệt mỏi. Cho đến khi một người đàn anh chỉ cho tôi cách quản lý thời gian bằng phương pháp quả cà chua. Nó giúp tôi tập trung cao độ và giải quyết công việc chỉ trong 2 tiếng.",
                cta: "Hãy bấm nút follow để cùng tôi phát triển bản thân mỗi ngày nhé!"
            }
        },
        entertainment: {
            funny: {
                hook: "Khi bạn cố gắng làm [Hành động] nhưng đời không như là mơ...",
                body: "Tưởng tượng trong đầu là ngầu lòi, đẹp trai lắm. Thực tế thì té sấp mặt luôn mọi người ạ! Nhưng mà không sao, thất bại là mẹ thành công, xem cái biểu cảm của đứa bạn đi cùng kìa, đúng kiểu bất lực luôn.",
                cta: "Bấm nút share để troll đứa bạn thân của bạn ngay đi nào!"
            },
            dramatic: {
                hook: "Đừng bao giờ tin vào những gì bạn nhìn thấy trên mạng xã hội...",
                body: "Đây là hậu trường thực tế đằng sau những bức ảnh lung linh triệu like. Trông thì sang chảnh nhưng thực chất tụi mình phải lăn lộn dưới nắng gắt 3 tiếng đồng hồ, chụp hàng trăm tấm mới chọn được một. Đúng là nghệ thuật là ánh trăng lừa dối!",
                cta: "Để lại ý kiến của bạn ở phần bình luận xem bạn có bất ngờ không nhé!"
            },
            knowledge: {
                hook: "Tiết lộ hậu trường dựng video kỹ xảo triệu view cực dễ làm bằng điện thoại...",
                body: "Nhiều bạn hỏi mình làm hiệu ứng biến hình này như thế nào. Hôm nay mình sẽ hướng dẫn chi tiết: Đầu tiên quay 2 phân cảnh nối tiếp nhau. Sau đó đưa vào CapCut dùng tính năng 'Đè' và 'Mặt nạ' để ghép khớp chuyển động là xong.",
                cta: "Lưu lại video này và làm thử ngay. Chúc các bạn thành công!"
            },
            story: {
                hook: "Câu chuyện dở khóc dở cười của tụi mình trong buổi quay hôm nay...",
                body: "Hôm nay cả nhóm hẹn nhau đi quay ngoại cảnh từ 5h sáng để lấy bình minh. Đi được nửa đường thì trời mưa tầm tã, thiết bị thì ướt hết. Nhưng cuối cùng cả đám quyết định quay dưới mưa luôn và tạo ra những thước phim cực chill này.",
                cta: "Nếu thấy tinh thần của tụi mình tuyệt vời thì tặng 1 tym nhé!"
            }
        },
        review: {
            funny: {
                hook: "Đập hộp món đồ công nghệ độc lạ nhất quả đất: Mua về chỉ để tấu hài?",
                body: "Nhìn cái ngoại hình củ chuối này đố ai biết nó là cái gì luôn. Shop quảng cáo là giúp thư giãn đầu óc, nhưng mình dùng xong thấy tăng xông luôn vì độ hài hước của nó. Tuy nhiên điểm cộng là cực kỳ giải trí và thích hợp làm quà tặng troll bạn bè.",
                cta: "Các bạn thấy món đồ này thế nào? Link mua mình ghim ở bio nha!"
            },
            dramatic: {
                hook: "Đừng mua [Sản phẩm] này nếu bạn không muốn rước bực vào người!",
                body: "Hôm nay mình sẽ review chân thực nhất, không nhận 1 đồng quảng cáo. Con máy này có 3 nhược điểm chí mạng: Pin tụt nhanh, thiết kế bám vân tay và loa hơi rè. Điểm cộng duy nhất là camera chụp đẹp nhưng không đáng để đánh đổi tầm giá này.",
                cta: "Follow mình để xem thêm nhiều bài review chân thực không bôi đen không làm bóng!"
            },
            knowledge: {
                hook: "So sánh chi tiết 2 sản phẩm hot nhất phân khúc: Đâu mới là chân ái?",
                body: "Sản phẩm A nổi bật về độ bền và hiệu năng mạnh mẽ phù hợp cho dân chuyên nghiệp. Sản phẩm B lại ăn điểm nhờ thiết kế thời trang, dễ sử dụng cho người mới bắt đầu. Nếu ngân sách hạn hẹp thì nên chọn sản phẩm B vì tối ưu chi phí hơn.",
                cta: "Lựa chọn của bạn là gì? Vote ở dưới bình luận cho mình biết nhé!"
            },
            story: {
                hook: "Đây là lý do tôi quyết định vứt xó con máy cũ để lên đời siêu phẩm này...",
                body: "Dùng con máy cũ 3 năm trời giật lag khó chịu dã man. Sau khi đổi sang em này cảm giác như bước sang thế giới mới. Màn hình 120Hz siêu mượt, xử lý tác vụ nặng trong nháy mắt. Trải nghiệm thực sự đáng đồng tiền bát gạo.",
                cta: "Bạn có muốn mình làm video hướng dẫn cách săn sale em này giá rẻ không? Bình luận nhé!"
            }
        }
    };

    const hookTypes = {
        controversial: {
            name: "Tranh cãi & Giật gân",
            hooks: [
                "Đừng xem video này nếu bạn muốn nghèo cả đời...",
                "Sự thật phũ phàng về việc làm giàu mà các khóa học giấu bạn...",
                "99% mọi người đang hiểu sai hoàn toàn về vấn đề này...",
                "Tôi cá là bạn sẽ hối hận nếu lướt qua video này trong 3 giây...",
                "Dừng ngay việc [Hành động] lại nếu không muốn rước họa vào thân..."
            ]
        },
        curiosity: {
            name: "Tò mò & Bí ẩn",
            hooks: [
                "Bí mật đằng sau những video triệu view mà không ai nói cho bạn...",
                "Hóa ra đây là cách mà người giàu vận hành dòng tiền của họ...",
                "Tôi đã tìm ra một mẹo ẩn trên CapCut giúp dựng video cực nhanh...",
                "Đây là món đồ độc lạ nhất mình từng mua trên TikTok Shop...",
                "Điều gì sẽ xảy ra nếu bạn áp dụng quy tắc 5 giây này mỗi ngày..."
            ]
        },
        problem: {
            name: "Giải quyết Nỗi đau (Problem-Solving)",
            hooks: [
                "Cách giải quyết dứt điểm tình trạng bí ý tưởng xây kênh TikTok...",
                "Làm sao để kiếm 10 triệu đầu tiên từ affiliate mà không cần vốn...",
                "Mẹo nhỏ giúp video của bạn thoát cảnh lẹt đẹt 200 view...",
                "Bạn bị mất ngủ triền miên? Đây là giải pháp khoa học dành cho bạn...",
                "Làm thế nào để nói chuyện tự tin trước camera cực kỳ đơn giản..."
            ]
        },
        value: {
            name: "Trao Giá trị Nhanh (Quick Value)",
            hooks: [
                "3 công cụ AI miễn phí giúp bạn làm video tự động từ A-Z...",
                "Công thức viết tiêu đề thu hút người xem ngay từ giây đầu tiên...",
                "Top 3 ngách làm video dễ lên xu hướng nhất trong năm nay...",
                "Quy trình 5 bước xây dựng kênh TikTok từ con số 0 cực chuẩn...",
                "Tải ngay 3 ứng dụng này nếu bạn muốn chỉnh sửa video như dân chuyên..."
            ]
        }
    };

    // DOM Elements for generators
    const btnGenerateScript = document.getElementById('btn-generate-script');
    const inputNiche = document.getElementById('select-niche');
    const inputTone = document.getElementById('select-tone');
    const inputAudience = document.getElementById('input-audience');
    const inputProduct = document.getElementById('input-product');
    const scriptOutput = document.getElementById('script-output');

    const btnGenerateHooks = document.getElementById('btn-generate-hooks');
    const inputHookTopic = document.getElementById('input-hook-topic');
    const hooksOutput = document.getElementById('hooks-output');

    // Script Generator Action
    if (btnGenerateScript) {
        btnGenerateScript.addEventListener('click', () => {
            const niche = inputNiche.value;
            const tone = inputTone.value;
            const audience = inputAudience.value.trim() || 'Người xem trên TikTok';
            const product = inputProduct.value.trim() || 'sản phẩm / dịch vụ';

            // Get template
            const nicheData = scriptDatabase[niche] || scriptDatabase['affiliate'];
            const template = nicheData[tone] || nicheData['knowledge'];

            // Replace placeholders
            let hookText = template.hook.replace(/\[Tên sản phẩm\]/g, product).replace(/\[Chủ đề\]/g, product);
            let bodyText = template.body.replace(/\[Tên sản phẩm\]/g, product).replace(/\[Nhập vấn đề\]/g, 'giải quyết triệt để nỗi đau của bạn').replace(/\[Chủ đề\]/g, product);
            let ctaText = template.cta.replace(/\[Tên sản phẩm\]/g, product);

            // Generate HTML
            scriptOutput.innerHTML = `
                <div class="output-header">
                    <div class="output-title">🎬 KỊCH BẢN ĐÃ TẠO THÀNH CÔNG</div>
                    <div class="action-buttons">
                        <button class="icon-btn" id="btn-copy-script" title="Sao chép kịch bản"><i class="fas fa-copy">📄</i></button>
                    </div>
                </div>
                <div class="script-content">
                    <div class="script-section hook">
                        <div class="script-label">PHẦN 1: HOOK 3 GIÂY ĐẦU (Giữ chân người xem)</div>
                        <div class="script-text">"${hookText}"</div>
                        <div class="script-note">💡 <strong>Visual:</strong> Khung cảnh hành động bất ngờ / Cận cảnh mặt biểu cảm ngạc nhiên. Chèn chữ to chính giữa màn hình.</div>
                    </div>
                    <div class="script-section body">
                        <div class="script-label">PHẦN 2: THÂN BÀI (Giá trị / Story / Giải quyết vấn đề)</div>
                        <div class="script-text">"${bodyText}"</div>
                        <div class="script-note">💡 <strong>Visual:</strong> Quay B-roll cận cảnh chi tiết, chuyển cảnh nhanh mỗi 1.5 - 2 giây. Chèn nhạc nền có nhịp beat cuốn hút.</div>
                    </div>
                    <div class="script-section cta">
                        <div class="script-label">PHẦN 3: KÊU GỌI HÀNH ĐỘNG (Call to Action)</div>
                        <div class="script-text">"${ctaText}"</div>
                        <div class="script-note">💡 <strong>Visual:</strong> Chỉ tay hướng xuống góc trái (nếu làm affiliate) hoặc chỉ vào Avatar kêu gọi follow.</div>
                    </div>
                </div>
            `;
            scriptOutput.style.display = 'block';

            // Automatic sync to preview phone description
            const finalCaption = `${hookText} 🚀 #viral #growth #trends #${niche}`;
            inputDesc.value = finalCaption;
            updatePreview();

            // Copy button logic
            const btnCopy = document.getElementById('btn-copy-script');
            if (btnCopy) {
                btnCopy.addEventListener('click', () => {
                    const fullText = `[PHẦN 1: HOOK]\n${hookText}\n\n[PHẦN 2: NỘI DUNG]\n${bodyText}\n\n[PHẦN 3: CTA]\n${ctaText}`;
                    navigator.clipboard.writeText(fullText).then(() => {
                        btnCopy.innerHTML = '✅';
                        setTimeout(() => { btnCopy.innerHTML = '📄'; }, 2000);
                    });
                });
            }
        });
    }

    // Hook Generator Action
    if (btnGenerateHooks) {
        btnGenerateHooks.addEventListener('click', () => {
            const topic = inputHookTopic.value.trim();
            if (!topic) {
                alert('Vui lòng nhập chủ đề video để sinh Hook!');
                return;
            }

            let htmlContent = `
                <div class="output-header">
                    <div class="output-title">🔥 12 HOOK GIỮ CHÂN TRIỆU VIEW CHO CHỦ ĐỀ: "${topic.toUpperCase()}"</div>
                </div>
                <div class="hooks-list">
            `;

            // Loop through hook categories
            Object.keys(hookTypes).forEach(key => {
                const category = hookTypes[key];
                category.hooks.slice(0, 3).forEach((hk, index) => {
                    let finalHook = hk.replace(/\[Hành động\]/g, topic).replace(/\[Chủ đề\]/g, topic).replace(/\[Mục tiêu\]/g, topic);
                    // Add rating index based on behavior triggers
                    const ratings = ["9.8/10 (Tò mò cực cao)", "9.5/10 (Giải quyết nhanh)", "9.2/10 (Gây tranh cãi)"];
                    
                    htmlContent += `
                        <div class="hook-card">
                            <div class="hook-main">
                                <div class="hook-tag">${category.name}</div>
                                <div class="hook-title-text">${finalHook}</div>
                            </div>
                            <div class="hook-rating">${ratings[index] || "9.0/10"}</div>
                        </div>
                    `;
                });
            });

            htmlContent += `</div>`;
            hooksOutput.innerHTML = htmlContent;
            hooksOutput.style.display = 'block';

            // Add click-to-copy to hook cards
            const hookCards = hooksOutput.querySelectorAll('.hook-card');
            hookCards.forEach(card => {
                card.style.cursor = 'pointer';
                card.addEventListener('click', () => {
                    const txt = card.querySelector('.hook-title-text').textContent;
                    navigator.clipboard.writeText(txt).then(() => {
                        const originalRating = card.querySelector('.hook-rating').innerHTML;
                        card.querySelector('.hook-rating').innerHTML = '✅ Đã Copy';
                        card.querySelector('.hook-rating').style.background = 'rgba(254, 44, 85, 0.2)';
                        card.querySelector('.hook-rating').style.color = '#FE2C55';
                        setTimeout(() => {
                            card.querySelector('.hook-rating').innerHTML = originalRating;
                            card.querySelector('.hook-rating').style.background = 'rgba(37, 244, 238, 0.1)';
                            card.querySelector('.hook-rating').style.color = '#25F4EE';
                        }, 1500);
                    });
                });
            });
        });
    }

    // Hashtag & SEO Generator
    const btnGenerateHashtags = document.getElementById('btn-generate-hashtags');
    const inputHashtagNiche = document.getElementById('select-hashtag-niche');
    const hashtagOutput = document.getElementById('hashtag-output');
    const generatedTagsGrid = document.getElementById('generated-tags-grid');

    const hashtagDatabase = {
        affiliate: ["#affiliate", "#tiktokshop", "#reviewanngon", "#reviewcongnghe", "#goclamdep", "#shopeesale", "#muataitiktokshop", "#unbox", "#sandeal", "#reviewchanthuc"],
        knowledge: ["#kienthuc", "#phatrienbanthan", "#tuaduy", "#sachhay", "#learnontiktok", "#gockhuyenhoc", "#tipsandtricks", "#education", "#hieubiet", "#baihoccuocsong"],
        entertainment: ["#entertainment", "#haihuoc", "#vlog", "#gaming", "#dailyvlog", "#fyp", "#xuhuong", "#haihuocvietnam", "#troll", "#funnyvideos"],
        review: ["#review", "#danhgia", "#congnghe", "#unbox", "#reviewmypham", "#trainghiem", "#muasam", "#tiendung", "#cookingreview", "#dochoi"]
    };

    if (btnGenerateHashtags && generatedTagsGrid) {
        btnGenerateHashtags.addEventListener('click', () => {
            const niche = inputHashtagNiche.value;
            const specificTags = hashtagDatabase[niche] || hashtagDatabase['affiliate'];
            const generalTags = ["#fyp", "#xuhuong", "#viral", "#tiktoknews", "#trending"];

            generatedTagsGrid.innerHTML = '';
            
            // Render specific tags
            specificTags.forEach(tag => {
                const badge = document.createElement('span');
                badge.className = 'tag-badge';
                badge.textContent = tag;
                generatedTagsGrid.appendChild(badge);
            });

            // Render general tags
            generalTags.forEach(tag => {
                const badge = document.createElement('span');
                badge.className = 'tag-badge';
                badge.style.color = '#FE2C55';
                badge.textContent = tag;
                generatedTagsGrid.appendChild(badge);
            });

            hashtagOutput.style.display = 'block';

            // Add click action to copy tags
            const badges = generatedTagsGrid.querySelectorAll('.tag-badge');
            badges.forEach(badge => {
                badge.addEventListener('click', () => {
                    navigator.clipboard.writeText(badge.textContent).then(() => {
                        const originalText = badge.textContent;
                        badge.textContent = 'Copied!';
                        badge.style.background = 'rgba(255, 255, 255, 0.2)';
                        setTimeout(() => {
                            badge.textContent = originalText;
                            badge.style.background = 'rgba(255, 255, 255, 0.05)';
                        }, 1000);
                    });
                });
            });
        });
    }

    // Engagement Calculator
    const btnCalc = document.getElementById('btn-calc-engagement');
    const inputViews = document.getElementById('calc-views');
    const inputLikes = document.getElementById('calc-likes');
    const inputComments = document.getElementById('calc-comments');
    const calcResult = document.getElementById('calc-result');
    const calcVal = document.getElementById('calc-val');
    const calcLabel = document.getElementById('calc-label');

    if (btnCalc) {
        btnCalc.addEventListener('click', () => {
            const views = parseFloat(inputViews.value);
            const likes = parseFloat(inputLikes.value) || 0;
            const comments = parseFloat(inputComments.value) || 0;

            if (!views || views <= 0) {
                alert('Vui lòng nhập số lượt xem (lớn hơn 0)!');
                return;
            }

            const engagement = ((likes + comments) / views) * 100;
            calcVal.textContent = engagement.toFixed(2) + '%';

            // Rate calculation analysis
            if (engagement < 1.5) {
                calcVal.className = 'calc-val low';
                calcLabel.textContent = '🔴 Sức khỏe Kênh Thấp (Cần tối ưu lại Hook giữ chân)';
            } else if (engagement >= 1.5 && engagement < 4) {
                calcVal.className = 'calc-val average';
                calcLabel.textContent = '🟠 Tương tác Trung Bình (Ổn định, hãy tăng Call to Action)';
            } else if (engagement >= 4 && engagement < 8) {
                calcVal.className = 'calc-val good';
                calcLabel.textContent = '🟢 Tương tác Tốt (Thuật toán đang phân phối rất tốt!)';
            } else {
                calcVal.className = 'calc-val good';
                calcLabel.textContent = '🔥 Xu Hướng Viral Cực Mạnh! Tiếp tục duy trì phong độ!';
            }

            calcResult.style.display = 'flex';
        });
    }
});
