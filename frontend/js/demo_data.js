/**
 * Demo Data - ข้อมูลข่าวจริงจากแหล่งข่าวจริง
 * ลิงก์ทั้งหมดเป็นข่าวจริงที่สามารถคลิกดูได้
 * อัปเดต: 15 กุมภาพันธ์ 2568
 */

const DEMO_NEWS = [
    {
        id: 1,
        title: "ตามรอย Lisa ด้วยกิจกรรม 'รักเธอที่รักไทย' จ.แม่ฮ่องสอน",
        content: "บ้านรักไทย หมู่บ้านเล็กๆ ที่มีชื่อเสียงโด่งดังระดับโลก หลังสมาชิกวง Blackpink อย่าง 'ลิซ่า' ได้มาเยือนและถ่ายทอดเรื่องราวลงบนโซเชียลมีเดียส่วนตัว ส่งผลให้บ้านรักไทยติดอันดับ Top Village 2025",
        summary: "ตามรอยลิซ่า บ้านรักไทย แม่ฮ่องสอน",
        url: "https://www.chiangmainews.co.th/maehongson/3882504/",
        source: "เชียงใหม่นิวส์",
        source_type: "rss",
        province: "maehongson",
        category: "economy",
        severity: "low",
        latitude: 19.2990,
        longitude: 97.9656,
        published_at: "2026-02-15T14:30:00Z",
        image_url: "",
        keywords: ["ลิซ่า", "Blackpink", "บ้านรักไทย", "แม่ฮ่องสอน"]
    },
    {
        id: 2,
        title: "เศรษฐกิจสร้างสรรค์ ตำนานจอเงินจีนคืนชีพกลางเมืองน่าน!",
        content: "แฟชั่นโชว์ตรุษจีน 'China Town of Nan 2026' ภายในงานเทศกาลตรุษจีน จากจีนสู่ไทยสุขใจในแผ่นดินน่าน นำเสนอเศรษฐกิจสร้างสรรค์ที่ผสมผสานวัฒนธรรมจีนและท้องถิ่น",
        summary: "เทศกาลตรุษจีน น่าน 2026",
        url: "https://www.chiangmainews.co.th/social/3881513/",
        source: "เชียงใหม่นิวส์",
        source_type: "rss",
        province: "nan",
        category: "social",
        severity: "low",
        latitude: 18.7757,
        longitude: 100.7731,
        published_at: "2026-02-13T16:00:00Z",
        image_url: "",
        keywords: ["ตรุษจีน", "น่าน", "China Town", "เศรษฐกิจสร้างสรรค์"]
    },
    {
        id: 3,
        title: "เจาะแผนแก้ฝุ่นภาคเหนือ ปี 69 - Thai PBS",
        content: "พื้นที่ควบคุมไฟป่า 45 ล้านไร่ แบ่งตามกลุ่มป่ามี 12 กลุ่มป่าขนาดใหญ่ในภาคเหนือ เป้าหมายปีนี้แบ่งเป็นสองระยะ ระยะเตรียมการ และระยะปฏิบัติการ ปี 2569 ยกระดับจากปี 2568",
        summary: "แผนแก้ฝุ่นภาคเหนือ ปี 2569",
        url: "https://www.thaipbs.or.th/news/content/501157",
        source: "Thai PBS",
        source_type: "rss",
        province: "chiangmai",
        category: "health",
        severity: "high",
        latitude: 18.7883,
        longitude: 98.9853,
        published_at: "2026-01-16T10:00:00Z",
        image_url: "",
        keywords: ["PM2.5", "ฝุ่นควัน", "ภาคเหนือ", "ไฟป่า"]
    },
    {
        id: 4,
        title: "เลือกตั้งจบ...แต่ฝุ่น PM2.5 ไม่จบ! คนเหนือถามดังๆ 'รัฐบาลใหม่' จะจัดการอย่างไร",
        content: "ภาคประชาชนเชียงใหม่-เชียงราย ประสานเสียงวิเคราะห์ทิศทางฝุ่นหลังเลือกตั้ง 'ยังไม่เห็นแสงสว่าง' แถมปีนี้ 'งบกลางเป็นศูนย์' ชาวบ้านต้องควักเนื้อซื้อเครื่องเป่าลมกันเอง",
        summary: "PM2.5 ภาคเหนือยังหนัก หลังเลือกตั้ง",
        url: "https://theactive.thaipbs.or.th/news/pollution-20260214",
        source: "Thai PBS",
        source_type: "rss",
        province: "chiangmai",
        category: "health",
        severity: "high",
        latitude: 18.7883,
        longitude: 98.9853,
        published_at: "2026-02-14T10:00:00Z",
        image_url: "",
        keywords: ["PM2.5", "ฝุ่นควัน", "เชียงใหม่", "เชียงราย"]
    },
    {
        id: 5,
        title: "เชียงใหม่เปิดงาน 'เทศกาลงานออกแบบเชียงใหม่ 2568'",
        content: "CEA ร่วมกับจังหวัดเชียงใหม่เปิด 'เทศกาลงานออกแบบเชียงใหม่ 2568' ปีที่ 11 ยกระดับท้องถิ่นสู่สากลด้วยแนวคิด 'โลคัลพลัส' ต่อยอดพลังท้องถิ่นสู่การเติบโตอย่างยั่งยืน",
        summary: "Chiang Mai Design Week 2025",
        url: "https://www.chiangmainews.co.th/news/3840282/",
        source: "เชียงใหม่นิวส์",
        source_type: "rss",
        province: "chiangmai",
        category: "economy",
        severity: "low",
        latitude: 18.7883,
        longitude: 98.9853,
        published_at: "2025-12-06T09:00:00Z",
        image_url: "",
        keywords: ["Design Week", "เชียงใหม่", "งานออกแบบ"]
    },
    {
        id: 6,
        title: "เลือกตั้ง 2569 : สรุปที่นั่ง สส.ภาคเหนือ กล้าธรรม ผงาด 20 ที่",
        content: "คาดการณ์ สส.ภาคเหนือ แยกตามพรรคการเมือง 1.พรรคภูมิใจไทย 26 ที่นั่ง 2.พรรคกล้าธรรม 20 ที่นั่ง 3.พรรคประชาชน 14 ที่นั่ง",
        summary: "ผลเลือกตั้ง สส.ภาคเหนือ 2569",
        url: "https://www.thaipbs.or.th/news/content/502004",
        source: "Thai PBS",
        source_type: "rss",
        province: "chiangmai",
        category: "social",
        severity: "medium",
        latitude: 18.7883,
        longitude: 98.9853,
        published_at: "2026-02-09T08:00:00Z",
        image_url: "",
        keywords: ["เลือกตั้ง", "สส.ภาคเหนือ", "กล้าธรรม", "ภูมิใจไทย"]
    },
    {
        id: 7,
        title: "ประกาศ กทม. และ 4 จังหวัดภาคเหนือเป็น 'เขตควบคุมมลพิษ'",
        content: "คกก.สิ่งแวดล้อม ไฟเขียว ประกาศให้ กทม. เชียงใหม่ เชียงราย ลำพูน แม่ฮ่องสอน เป็นเขตควบคุมมลพิษ เพื่อให้หน่วยงานมีอำนาจในการออกมาตรการเร่งด่วนแก้ปัญหาฝุ่น",
        summary: "5 จังหวัดเป็นเขตควบคุมมลพิษ",
        url: "https://theactive.thaipbs.or.th/news/pollution-20250908",
        source: "Thai PBS",
        source_type: "rss",
        province: "chiangmai",
        category: "health",
        severity: "high",
        latitude: 18.7883,
        longitude: 98.9853,
        published_at: "2025-09-08T10:00:00Z",
        image_url: "",
        keywords: ["เขตควบคุมมลพิษ", "PM2.5", "เชียงใหม่", "เชียงราย"]
    },
    {
        id: 8,
        title: "ม่วนใจ๋ไปกับ 'ChiangMai Family Fun Fair 2025' เทศกาลบอลลูน",
        content: "เทศกาลบอลลูนสัญจรเชียงใหม่-ครอบครัวสุขสันต์ วันที่ 24-28 ธันวาคม 2568 เวลา 15.00-21.00 น. ณ สนามกีฬาสมโภชเชียงใหม่ 700 ปี",
        summary: "เทศกาลบอลลูนเชียงใหม่ 2025",
        url: "https://www.chiangmainews.co.th/%E0%B8%81%E0%B8%B4%E0%B8%88%E0%B8%81%E0%B8%A3%E0%B8%A3%E0%B8%A1%E0%B8%A0%E0%B8%B2%E0%B8%84%E0%B9%80%E0%B8%AB%E0%B8%99%E0%B8%B7%E0%B8%AD/3854047/",
        source: "เชียงใหม่นิวส์",
        source_type: "rss",
        province: "chiangmai",
        category: "social",
        severity: "low",
        latitude: 18.7883,
        longitude: 98.9853,
        published_at: "2025-12-24T15:00:00Z",
        image_url: "",
        keywords: ["บอลลูน", "เทศกาล", "เชียงใหม่", "ครอบครัว"]
    },
    {
        id: 9,
        title: "ผลเลือกตั้ง 2569 : สนามภาคเหนือ 'ประชาชน' ตีที่มั่นเพื่อไทย",
        content: "นับคะแนนเลือกตั้ง 'ภาคเหนือ' คาดสนาม 'เชียงใหม่' ไร้ว่าที่ สส.เพื่อไทย ถูกประชาชนตีแตก 6 เขต-กล้าธรรม 4 เขต ส่วนภูมิใจไทยเหมาทุกเขต 3 จังหวัด",
        summary: "ผลเลือกตั้งภาคเหนือ ประชาชนตีเพื่อไทย",
        url: "https://www.thaipbs.or.th/news/content/501947",
        source: "Thai PBS",
        source_type: "rss",
        province: "chiangmai",
        category: "social",
        severity: "medium",
        latitude: 18.7883,
        longitude: 98.9853,
        published_at: "2026-02-08T08:00:00Z",
        image_url: "",
        keywords: ["เลือกตั้ง", "ภาคเหนือ", "เพื่อไทย", "ประชาชน"]
    },
    {
        id: 10,
        title: "พายุบัวลอย กระทบน้ำท่วมหลายจังหวัดภาคเหนือ",
        content: "อิทธิพลของพายุบัวลอย ทำให้มีฝนตกหนักในภาคเหนือ เกิดน้ำป่าไหลเข้าท่วมหลายจังหวัด ขณะนี้หน่วยงานที่เกี่ยวข้องเร่งให้การช่วยเหลือผู้ประสบภัยแล้ว",
        summary: "พายุบัวลอย น้ำท่วมภาคเหนือ",
        url: "https://www.thaipbs.or.th/news/content/357126",
        source: "Thai PBS",
        source_type: "rss",
        province: "chiangmai",
        category: "disaster",
        severity: "high",
        latitude: 18.7883,
        longitude: 98.9853,
        published_at: "2025-09-30T10:00:00Z",
        image_url: "",
        keywords: ["พายุบัวลอย", "น้ำท่วม", "ภาคเหนือ", "น้ำป่า"]
    },
    {
        id: 11,
        title: "อัปเดตน้ำท่วมภาคเหนือ น่าน-แพร่ หลายพื้นที่ยังอ่วม",
        content: "จ.แพร่ 'แม่น้ำยม' ทะลักเข้าท่วมเขตเมืองตั้งแต่เช้า กระทบแล้ว 5 อำเภอ ส่วนที่ 'น่าน' แม้น้ำจะเริ่มลดระดับ แต่หลายพื้นที่ยังได้รับผลกระทบ",
        summary: "น้ำท่วมแพร่-น่าน หลายพื้นที่ยังอ่วม",
        url: "https://www.thaipbs.or.th/news/content/354655",
        source: "Thai PBS",
        source_type: "rss",
        province: "phrae",
        category: "disaster",
        severity: "high",
        latitude: 18.1446,
        longitude: 100.1403,
        published_at: "2025-07-25T08:00:00Z",
        image_url: "",
        keywords: ["น้ำท่วม", "แพร่", "น่าน", "แม่น้ำยม"]
    },
    {
        id: 12,
        title: "น้ำท่วมเหนือยังรุนแรง ฝนตกหนัก-น้ำล้นตลิ่ง เร่งอพยพชาวบ้าน",
        content: "น้ำท่วมหนักในภาคเหนือ สุโขทัย ศรีสำโรง-ปากแควจมน้ำ ดินถล่มท่าสองยาง ตลาดริมเมยแม่สอดอ่วม กว๊านพะเยาน้ำพุ่ง ชาวบ้านอพยพ เฝ้าระวังต่อเนื่อง",
        summary: "น้ำท่วมภาคเหนือ ฝนตกหนัก อพยพ",
        url: "https://www.thaipbs.or.th/news/content/354783",
        source: "Thai PBS",
        source_type: "rss",
        province: "phayao",
        category: "disaster",
        severity: "critical",
        latitude: 19.1683,
        longitude: 99.9020,
        published_at: "2025-07-28T10:00:00Z",
        image_url: "",
        keywords: ["น้ำท่วม", "ภาคเหนือ", "ดินถล่ม", "อพยพ"]
    }
];

// Province centers for map
const PROVINCE_CENTERS = {
    national: { name: "ส่วนกลาง", lat: 13.7563, lng: 100.5018, emoji: "🇹🇭" },
    north: { name: "ภาคเหนือ", lat: 18.7883, lng: 98.9853, emoji: "🐘" },
    northeast: { name: "ภาคอีสาน", lat: 16.4322, lng: 102.8236, emoji: "🦕" },
    central: { name: "ภาคกลาง", lat: 14.3505, lng: 100.5583, emoji: "🏛️" },
    east: { name: "ภาคตะวันออก", lat: 13.3611, lng: 100.9847, emoji: "🏖️" },
    west: { name: "ภาคตะวันตก", lat: 13.5283, lng: 99.8134, emoji: "⛰️" },
    south: { name: "ภาคใต้", lat: 7.8804, lng: 98.3923, emoji: "🏝️" }
};

// Category colors
const CATEGORY_COLORS = {
    disaster: '#ef4444',
    health: '#10b981',
    security: '#f59e0b',
    economy: '#3b82f6',
    social: '#8b5cf6',
    general: '#6b7280'
};

// Severity colors
const SEVERITY_COLORS = {
    critical: '#dc2626',
    high: '#ea580c',
    medium: '#ca8a04',
    low: '#16a34a'
};

// Source icons
const SOURCE_ICONS = {
    rss: 'fa-rss',
    facebook: 'fa-facebook',
    twitter: 'fa-twitter',
    youtube: 'fa-youtube',
    tiktok: 'fa-music'
};

// Export for use in other files
window.DEMO_NEWS = DEMO_NEWS;
window.PROVINCE_CENTERS = PROVINCE_CENTERS;
window.CATEGORY_COLORS = CATEGORY_COLORS;
window.SEVERITY_COLORS = SEVERITY_COLORS;
window.SOURCE_ICONS = SOURCE_ICONS;
