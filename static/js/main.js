// 全局变量
let currentPatient = null;
let currentConversation = '';

// DOM加载完成后初始化
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // 绑定事件监听器
    document.getElementById('searchBtn').addEventListener('click', searchPatient);
    document.getElementById('phoneNumber').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchPatient();
        }
    });
    
    document.getElementById('saveConversationBtn').addEventListener('click', saveConversation);
    document.getElementById('queryAiBtn').addEventListener('click', queryAI);
    document.getElementById('uploadDocBtn').addEventListener('click', uploadExperienceDoc);
    
    // 加载经验文档列表
    loadExperienceDocs();
}

// 搜索患者
async function searchPatient() {
    const phoneNumber = document.getElementById('phoneNumber').value.trim();
    
    if (!phoneNumber) {
        showMessage('请输入手机号码', 'error');
        return;
    }
    
    try {
        showLoading('正在搜索患者信息...');
        
        // 获取患者信息
        const response = await fetch(`/api/caller/${phoneNumber}`);
        const patient = await response.json();
        
        if (response.ok) {
            currentPatient = patient;
            displayPatientInfo(patient);
            await loadCallRecords(patient.id);
        } else {
            showMessage(patient.error || '搜索失败', 'error');
        }
    } catch (error) {
        console.error('搜索患者失败:', error);
        showMessage('搜索失败，请检查网络连接', 'error');
    } finally {
        hideLoading();
    }
}

// 显示患者信息
function displayPatientInfo(patient) {
    const patientInfo = document.getElementById('patientInfo');
    patientInfo.innerHTML = `
        <div class="patient-card">
            <h3>患者信息</h3>
            <div class="info-row">
                <span class="label">手机号:</span>
                <span class="value">${patient.phone_number}</span>
            </div>
            <div class="info-row">
                <span class="label">姓名:</span>
                <input type="text" id="patientName" value="${patient.name || ''}" 
                       placeholder="请输入患者姓名" onchange="updatePatientName()">
            </div>
            <div class="info-row">
                <span class="label">创建时间:</span>
                <span class="value">${formatDateTime(patient.created_at)}</span>
            </div>
        </div>
    `;
}

// 加载通话记录
async function loadCallRecords(callerId) {
    try {
        const response = await fetch(`/api/call-records/${callerId}`);
        const data = await response.json();
        
        if (response.ok) {
            displayCallRecords(data.records);
        } else {
            showMessage(data.error || '加载通话记录失败', 'error');
        }
    } catch (error) {
        console.error('加载通话记录失败:', error);
        showMessage('加载通话记录失败', 'error');
    }
}

// 显示通话记录
function displayCallRecords(records) {
    const recordsList = document.getElementById('recordsList');
    
    if (!records || records.length === 0) {
        recordsList.innerHTML = '<div class="no-records">暂无通话记录</div>';
        return;
    }
    
    recordsList.innerHTML = records.map(record => `
        <div class="record-item" onclick="viewRecordDetail('${record.id}')">
            <div class="record-header">
                <span class="record-date">${formatDateTime(record.call_date)}</span>
                <span class="record-status">已完成</span>
            </div>
            <div class="record-summary">
                <div class="symptoms">症状: ${record.symptoms_summary || '无'}</div>
                <div class="advice">建议: ${record.advice_summary || '无'}</div>
            </div>
        </div>
    `).join('');
}

// 查看记录详情
async function viewRecordDetail(recordId) {
    try {
        showLoading('正在加载对话详情...');
        
        const response = await fetch(`/api/call-record/${recordId}`);
        const result = await response.json();
        
        if (response.ok) {
            showConversationDetail(result.record);
        } else {
            showMessage(result.error || '加载对话详情失败', 'error');
        }
    } catch (error) {
        console.error('加载对话详情失败:', error);
        showMessage('加载对话详情失败', 'error');
    } finally {
        hideLoading();
    }
}

// 显示对话详情模态框
function showConversationDetail(record) {
    // 创建模态框
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>对话记录详情</h3>
                <button class="close-btn" onclick="closeModal()">&times;</button>
            </div>
            <div class="modal-body">
                <div class="detail-section">
                    <h4>基本信息</h4>
                    <div class="detail-info">
                        <div class="detail-row">
                            <span class="detail-label">通话时间:</span>
                            <span class="detail-value">${formatDateTime(record.call_date)}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">患者手机:</span>
                            <span class="detail-value">${record.caller_phone || '未知'}</span>
                        </div>
                    </div>
                </div>
                
                <div class="detail-section">
                    <h4>对话内容</h4>
                    <div class="conversation-detail">
                        ${record.conversation_text || '无对话记录'}
                    </div>
                </div>
                
                <div class="detail-section">
                    <h4>症状总结</h4>
                    <div class="symptoms-detail">
                        ${record.symptoms_summary || '无症状记录'}
                    </div>
                </div>
                
                <div class="detail-section">
                    <h4>建议总结</h4>
                    <div class="advice-detail">
                        ${record.advice_summary || '无建议记录'}
                    </div>
                </div>
            </div>
            <div class="modal-footer">
                <button class="btn btn-secondary" onclick="closeModal()">关闭</button>
                <button class="btn btn-primary" onclick="exportRecord('${record.id}')">导出记录</button>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    // 添加模态框样式
    if (!document.getElementById('modal-styles')) {
        const modalStyles = document.createElement('style');
        modalStyles.id = 'modal-styles';
        modalStyles.textContent = `
            .modal-overlay {
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0,0,0,0.5);
                display: flex;
                justify-content: center;
                align-items: center;
                z-index: 2000;
            }
            
            .modal-content {
                background: white;
                border-radius: 15px;
                width: 90%;
                max-width: 800px;
                max-height: 90vh;
                overflow-y: auto;
                box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            }
            
            .modal-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 20px 25px;
                border-bottom: 2px solid #e2e8f0;
            }
            
            .modal-header h3 {
                color: #2d3748;
                margin: 0;
            }
            
            .close-btn {
                background: none;
                border: none;
                font-size: 24px;
                cursor: pointer;
                color: #a0aec0;
                padding: 0;
                width: 30px;
                height: 30px;
                display: flex;
                align-items: center;
                justify-content: center;
            }
            
            .close-btn:hover {
                color: #4a5568;
            }
            
            .modal-body {
                padding: 25px;
            }
            
            .detail-section {
                margin-bottom: 25px;
            }
            
            .detail-section h4 {
                color: #4a5568;
                margin-bottom: 15px;
                font-size: 1.1rem;
                border-bottom: 1px solid #e2e8f0;
                padding-bottom: 8px;
            }
            
            .detail-info {
                background: #f8fafc;
                border-radius: 8px;
                padding: 15px;
            }
            
            .detail-row {
                display: flex;
                justify-content: space-between;
                margin-bottom: 10px;
            }
            
            .detail-row:last-child {
                margin-bottom: 0;
            }
            
            .detail-label {
                font-weight: 600;
                color: #4a5568;
                min-width: 100px;
            }
            
            .detail-value {
                color: #2d3748;
                flex: 1;
                text-align: right;
            }
            
            .conversation-detail,
            .symptoms-detail,
            .advice-detail {
                background: #f8fafc;
                border-radius: 8px;
                padding: 15px;
                line-height: 1.6;
                color: #2d3748;
                white-space: pre-wrap;
            }
            
            .modal-footer {
                display: flex;
                justify-content: flex-end;
                gap: 15px;
                padding: 20px 25px;
                border-top: 2px solid #e2e8f0;
            }
        `;
        document.head.appendChild(modalStyles);
    }
}

// 关闭模态框
function closeModal() {
    const modal = document.querySelector('.modal-overlay');
    if (modal) {
        modal.remove();
    }
}

// 导出记录
function exportRecord(recordId) {
    // 这里可以实现导出功能
    showMessage('导出功能开发中...', 'info');
}

// 保存对话记录
async function saveConversation() {
    if (!currentPatient) {
        showMessage('请先搜索患者', 'error');
        return;
    }
    
    const conversationText = document.getElementById('conversationText').value.trim();
    const symptomsInput = document.getElementById('symptomsInput').value.trim();
    const adviceInput = document.getElementById('adviceInput').value.trim();
    
    if (!conversationText) {
        showMessage('请输入对话内容', 'error');
        return;
    }
    
    try {
        showLoading('正在保存对话记录...');
        
        const response = await fetch('/api/save-conversation', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                caller_id: currentPatient.id,
                conversation_text: conversationText,
                symptoms_summary: symptomsInput,
                advice_summary: adviceInput
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showMessage('对话记录保存成功', 'success');
            // 清空输入框
            document.getElementById('conversationText').value = '';
            document.getElementById('symptomsInput').value = '';
            document.getElementById('adviceInput').value = '';
            // 重新加载通话记录
            await loadCallRecords(currentPatient.id);
        } else {
            showMessage(result.error || '保存失败', 'error');
        }
    } catch (error) {
        console.error('保存对话记录失败:', error);
        showMessage('保存失败，请检查网络连接', 'error');
    } finally {
        hideLoading();
    }
}

// 查询AI
async function queryAI() {
    const question = document.getElementById('aiQuestion').value.trim();
    if (!question) {
        alert('请输入问题');
        return;
    }

    const resultDiv = document.getElementById('aiResult');
    resultDiv.innerHTML = '<div class="loading">正在思考中...</div>';

    try {
        const response = await fetch('/api/query-ai', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question })
        });

        const data = await response.json();
        
        if (data.error) {
            resultDiv.innerHTML = `<div class="error">错误: ${data.error}</div>`;
        } else {
            // 简化的AI回答显示
            resultDiv.innerHTML = `
                <div class="ai-response">
                    <div class="ai-answer">
                        <h4>智能体回答</h4>
                        <div class="answer-content">${data.answer}</div>
                    </div>
                    ${data.sources && data.sources.length > 0 ? `
                        <div class="ai-sources">
                            <h5>参考来源</h5>
                            <ul class="sources-list">
                                ${data.sources.map(source => `
                                    <li class="source-item">
                                        <strong>${source.title || '相关文档'}</strong>
                                        <p>${source.content.substring(0, 100)}...</p>
                                    </li>
                                `).join('')}
                            </ul>
                        </div>
                    ` : ''}
                </div>
            `;
        }
    } catch (error) {
        console.error('查询AI失败:', error);
        resultDiv.innerHTML = '<div class="error">查询失败，请重试</div>';
    }
}

// 上传经验文档
async function uploadExperienceDoc() {
    const title = document.getElementById('docTitle').value.trim();
    const content = document.getElementById('docContent').value.trim();
    
    if (!title || !content) {
        showMessage('请输入文档标题和内容', 'error');
        return;
    }
    
    try {
        showLoading('正在上传经验文档...');
        
        const response = await fetch('/api/experience-docs', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                title: title,
                content: content,
                category: 'experience'
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showMessage('经验文档上传成功', 'success');
            // 清空输入框
            document.getElementById('docTitle').value = '';
            document.getElementById('docContent').value = '';
            // 重新加载文档列表
            await loadExperienceDocs();
        } else {
            showMessage(result.error || '上传失败', 'error');
        }
    } catch (error) {
        console.error('上传经验文档失败:', error);
        showMessage('上传失败，请检查网络连接', 'error');
    } finally {
        hideLoading();
    }
}

// 加载经验文档列表
async function loadExperienceDocs() {
    try {
        const response = await fetch('/api/experience-docs');
        const result = await response.json();
        
        if (response.ok && result.documents) {
            displayExperienceDocs(result.documents);
        }
    } catch (error) {
        console.error('加载经验文档失败:', error);
    }
}

// 显示经验文档列表
function displayExperienceDocs(docs) {
    const docsList = document.getElementById('docsList');
    
    if (!docs || docs.length === 0) {
        docsList.innerHTML = '<div class="no-docs">暂无经验文档</div>';
        return;
    }
    
    docsList.innerHTML = docs.map(doc => `
        <div class="doc-item" onclick="viewDocDetail('${doc.id}')">
            <div class="doc-title">${doc.title}</div>
            <div class="doc-date">${formatDateTime(doc.upload_time)}</div>
            <div class="doc-actions">
                <button class="btn-small btn-edit" onclick="event.stopPropagation(); editDoc('${doc.id}')">编辑</button>
                <button class="btn-small btn-delete" onclick="event.stopPropagation(); deleteDoc('${doc.id}')">删除</button>
            </div>
        </div>
    `).join('');
}

// 查看文档详情
async function viewDocDetail(docId) {
    try {
        showLoading('正在加载文档详情...');
        
        const response = await fetch(`/api/experience-docs/${docId}`);
        const result = await response.json();
        
        if (response.ok) {
            showDocDetail(result.document);
        } else {
            showMessage(result.error || '加载文档详情失败', 'error');
        }
    } catch (error) {
        console.error('加载文档详情失败:', error);
        showMessage('加载文档详情失败', 'error');
    } finally {
        hideLoading();
    }
}

// 显示文档详情模态框
function showDocDetail(doc) {
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>经验文档详情</h3>
                <button class="close-btn" onclick="closeModal()">&times;</button>
            </div>
            <div class="modal-body">
                <div class="detail-section">
                    <h4>文档信息</h4>
                    <div class="detail-info">
                        <div class="detail-row">
                            <span class="detail-label">标题:</span>
                            <span class="detail-value">${doc.title}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">上传时间:</span>
                            <span class="detail-value">${formatDateTime(doc.upload_time)}</span>
                        </div>
                        <div class="detail-row">
                            <span class="detail-label">分类:</span>
                            <span class="detail-value">${doc.category || '经验文档'}</span>
                        </div>
                    </div>
                </div>
                
                <div class="detail-section">
                    <h4>文档内容</h4>
                    <div class="doc-content-detail">
                        ${doc.content.replace(/\n/g, '<br>')}
                    </div>
                </div>
            </div>
            <div class="modal-footer">
                <button class="btn btn-secondary" onclick="closeModal()">关闭</button>
                <button class="btn btn-primary" onclick="editDoc('${doc.id}')">编辑文档</button>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
}

// 编辑文档
async function editDoc(docId) {
    try {
        const response = await fetch(`/api/experience-docs/${docId}`);
        const result = await response.json();
        
        if (response.ok) {
            closeModal(); // 关闭详情模态框
            showEditDocModal(result.document);
        } else {
            showMessage(result.error || '加载文档失败', 'error');
        }
    } catch (error) {
        console.error('加载文档失败:', error);
        showMessage('加载文档失败', 'error');
    }
}

// 显示编辑文档模态框
function showEditDocModal(doc) {
    const modal = document.createElement('div');
    modal.className = 'modal-overlay';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h3>编辑经验文档</h3>
                <button class="close-btn" onclick="closeModal()">&times;</button>
            </div>
            <div class="modal-body">
                <div class="input-group">
                    <label for="editDocTitle">文档标题</label>
                    <input type="text" id="editDocTitle" value="${doc.title}" placeholder="请输入文档标题">
                </div>
                <div class="input-group">
                    <label for="editDocContent">文档内容</label>
                    <textarea id="editDocContent" rows="10" placeholder="请输入文档内容">${doc.content}</textarea>
                </div>
            </div>
            <div class="modal-footer">
                <button class="btn btn-secondary" onclick="closeModal()">取消</button>
                <button class="btn btn-primary" onclick="saveEditedDoc('${doc.id}')">保存修改</button>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
}

// 保存编辑的文档
async function saveEditedDoc(docId) {
    const title = document.getElementById('editDocTitle').value.trim();
    const content = document.getElementById('editDocContent').value.trim();
    
    if (!title || !content) {
        showMessage('请输入文档标题和内容', 'error');
        return;
    }
    
    try {
        showLoading('正在保存文档...');
        
        const response = await fetch(`/api/experience-docs/${docId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                title: title,
                content: content
            })
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showMessage('文档更新成功', 'success');
            closeModal();
            await loadExperienceDocs();
        } else {
            showMessage(result.error || '更新失败', 'error');
        }
    } catch (error) {
        console.error('更新文档失败:', error);
        showMessage('更新失败，请检查网络连接', 'error');
    } finally {
        hideLoading();
    }
}

// 删除文档
async function deleteDoc(docId) {
    if (!confirm('确定要删除这个经验文档吗？此操作不可恢复。')) {
        return;
    }
    
    try {
        showLoading('正在删除文档...');
        
        const response = await fetch(`/api/experience-docs/${docId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showMessage('文档删除成功', 'success');
            await loadExperienceDocs();
        } else {
            showMessage(result.error || '删除失败', 'error');
        }
    } catch (error) {
        console.error('删除文档失败:', error);
        showMessage('删除失败，请检查网络连接', 'error');
    } finally {
        hideLoading();
    }
}

// 更新患者姓名
async function updatePatientName() {
    if (!currentPatient) return;
    
    const name = document.getElementById('patientName').value.trim();
    
    try {
        const response = await fetch('/api/caller', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                phone_number: currentPatient.phone_number,
                name: name
            })
        });
        
        if (response.ok) {
            currentPatient.name = name;
            showMessage('患者姓名更新成功', 'success');
        }
    } catch (error) {
        console.error('更新患者姓名失败:', error);
    }
}

// 工具函数
function formatDateTime(dateString) {
    if (!dateString) return '未知';
    const date = new Date(dateString);
    return date.toLocaleString('zh-CN');
}

function showMessage(message, type = 'info') {
    // 创建消息元素
    const messageEl = document.createElement('div');
    messageEl.className = `message message-${type}`;
    messageEl.textContent = message;
    
    // 添加到页面
    document.body.appendChild(messageEl);
    
    // 3秒后自动移除
    setTimeout(() => {
        if (messageEl.parentNode) {
            messageEl.parentNode.removeChild(messageEl);
        }
    }, 3000);
}

function showLoading(message = '加载中...') {
    const loadingEl = document.getElementById('loading');
    if (loadingEl) {
        loadingEl.textContent = message;
        loadingEl.style.display = 'block';
    }
}

function hideLoading() {
    const loadingEl = document.getElementById('loading');
    if (loadingEl) {
        loadingEl.style.display = 'none';
    }
}