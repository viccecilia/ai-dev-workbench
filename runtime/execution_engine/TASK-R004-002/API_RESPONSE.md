I'll build the autonomous task queue engine that handles multiple tasks sequentially with round orchestration and summary. Let me analyze the existing system structure first.

<expected_file_structure>
/web/workbench/src/
  components/
    TaskQueueEngine.jsx    # New - Main queue engine component
    TaskQueueItem.jsx      # New - Individual queue item component
    RoundOrchestrator.jsx  # New - Round management component
  hooks/
    useTaskQueue.js       # New - Queue state management hook
  services/
    queueService.js       # New - Queue execution service
  styles/
    TaskQueueEngine.css   # New - Styling for queue components
</expected_file_structure>

<file_path>web/workbench/src/hooks/useTaskQueue.js</file_path>
```javascript
import { useState, useCallback, useRef } from 'react';

const QUEUE_STATUS = {
  IDLE: 'idle',
  RUNNING: 'running',
  PAUSED: 'paused',
  COMPLETED: 'completed',
  ERROR: 'error'
};

const TASK_STATUS = {
  PENDING: 'pending',
  RUNNING: 'running',
  COMPLETED: 'completed',
  FAILED: 'failed',
  SKIPPED: 'skipped'
};

export function useTaskQueue() {
  const [tasks, setTasks] = useState([]);
  const [queueStatus, setQueueStatus] = useState(QUEUE_STATUS.IDLE);
  const [currentTaskIndex, setCurrentTaskIndex] = useState(-1);
  const [roundSummary, setRoundSummary] = useState(null);
  const [errors, setErrors] = useState([]);
  const abortControllerRef = useRef(null);

  const addTask = useCallback((task) => {
    const newTask = {
      id: `task-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      status: TASK_STATUS.PENDING,
      result: null,
      error: null,
      startedAt: null,
      completedAt: null,
      ...task
    };
    setTasks(prev => [...prev, newTask]);
    return newTask.id;
  }, []);

  const addTasks = useCallback((newTasks) => {
    const tasksWithIds = newTasks.map(task => ({
      id: `task-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
      status: TASK_STATUS.PENDING,
      result: null,
      error: null,
      startedAt: null,
      completedAt: null,
      ...task
    }));
    setTasks(prev => [...prev, ...tasksWithIds]);
    return tasksWithIds.map(t => t.id);
  }, []);

  const removeTask = useCallback((taskId) => {
    setTasks(prev => prev.filter(t => t.id !== taskId));
  }, []);

  const reorderTasks = useCallback((fromIndex, toIndex) => {
    setTasks(prev => {
      const updated = [...prev];
      const [moved] = updated.splice(fromIndex, 1);
      updated.splice(toIndex, 0, moved);
      return updated;
    });
  }, []);

  const updateTask = useCallback((taskId, updates) => {
    setTasks(prev => prev.map(t => 
      t.id === taskId ? { ...t, ...updates } : t
    ));
  }, []);

  const clearQueue = useCallback(() => {
    setTasks([]);
    setQueueStatus(QUEUE_STATUS.IDLE);
    setCurrentTaskIndex(-1);
    setRoundSummary(null);
    setErrors([]);
  }, []);

  const executeTask = useCallback(async (task, apiEndpoint) => {
    const startTime = Date.now();
    updateTask(task.id, { 
      status: TASK_STATUS.RUNNING, 
      startedAt: new Date().toISOString() 
    });

    try {
      const response = await fetch(apiEndpoint || '/api/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          task: task.prompt || task.description || task.content,
          context: task.context || {},
          parameters: task.parameters || {}
        }),
        signal: abortControllerRef.current?.signal
      });

      if (!response.ok) {
        throw new Error(`API execution failed: ${response.statusText}`);
      }

      const result = await response.json();
      const endTime = Date.now();

      updateTask(task.id, {
        status: TASK_STATUS.COMPLETED,
        result: result,
        completedAt: new Date().toISOString(),
        duration: endTime - startTime
      });

      return { success: true, result, taskId: task.id };
    } catch (error) {
      if (error.name === 'AbortError') {
        updateTask(task.id, { 
          status: TASK_STATUS.SKIPPED,
          error: 'Task execution was cancelled'
        });
        return { success: false, error: 'cancelled', taskId: task.id };
      }

      updateTask(task.id, {
        status: TASK_STATUS.FAILED,
        error: error.message,
        completedAt: new Date().toISOString()
      });

      setErrors(prev => [...prev, { taskId: task.id, error: error.message }]);
      return { success: false, error: error.message, taskId: task.id };
    }
  }, [updateTask]);

  const runQueue = useCallback(async (apiEndpoint) => {
    if (tasks.length === 0) {
      setQueueStatus(QUEUE_STATUS.COMPLETED);
      return;
    }

    abortControllerRef.current = new AbortController();
    setQueueStatus(QUEUE_STATUS.RUNNING);
    setCurrentTaskIndex(0);
    setErrors([]);
    setRoundSummary(null);

    const results = [];
    const pendingTasks = [...tasks];

    for (let i = 0; i < pendingTasks.length; i++) {
      if (abortControllerRef.current.signal.aborted) {
        break;
      }

      setCurrentTaskIndex(i);
      const task = pendingTasks[i];
      const result = await executeTask(task, apiEndpoint);
      results.push(result);

      if (!result.success && result.error !== 'cancelled') {
        // Continue with next task on failure unless critical
        continue;
      }
    }

    const completedTasks = pendingTasks.filter((_, idx) => 
      results[idx]?.success
    );
    const failedTasks = pendingTasks.filter((_, idx) => 
      results[idx] && !results[idx].success && results[idx].error !== 'cancelled'
    );
    const skippedTasks = pendingTasks.filter((_, idx) => 
      results[idx]?.error === 'cancelled' || 
      (idx >= currentTaskIndex && abortControllerRef.current.signal.aborted)
    );

    const summary = {
      roundId: `round-${Date.now()}`,
      totalTasks: pendingTasks.length,
      completedTasks: completedTasks.length,
      failedTasks: failedTasks.length,
      skippedTasks: skippedTasks.length,
      startedAt: pendingTasks[0]?.startedAt || new Date().toISOString(),
      completedAt: new Date().toISOString(),
      errors: errors,
      taskResults: results,
      status: errors.length > 0 ? 'completed_with_errors' : 'success'
    };

    setRoundSummary(summary);
    setQueueStatus(
      errors.length > 0 ? QUEUE_STATUS.COMPLETED : QUEUE_STATUS.COMPLETED
    );
    setCurrentTaskIndex(-1);

    return summary;
  }, [tasks, executeTask, errors]);

  const pauseQueue = useCallback(() => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    setQueueStatus(QUEUE_STATUS.PAUSED);
  }, []);

  const resumeQueue = useCallback((apiEndpoint) => {
    const remainingTasks = tasks.filter(
      t => t.status === TASK_STATUS.PENDING || t.status === TASK_STATUS.FAILED
    );
    if (remainingTasks.length > 0) {
      setTasks(remainingTasks);
      setQueueStatus(QUEUE_STATUS.IDLE);
      runQueue(apiEndpoint);
    }
  }, [tasks, runQueue]);

  return {
    tasks,
    queueStatus,
    currentTaskIndex,
    roundSummary,
    errors,
    addTask,
    addTasks,
    removeTask,
    reorderTasks,
    updateTask,
    clearQueue,
    runQueue,
    pauseQueue,
    resumeQueue,
    QUEUE_STATUS,
    TASK_STATUS
  };
}
```

<file_path>web/workbench/src/services/queueService.js</file_path>
```javascript
/**
 * Queue Service - Handles task execution with retry logic and dependency resolution
 */

const DEFAULT_RETRY_CONFIG = {
  maxRetries: 2,
  retryDelay: 1000,
  backoffMultiplier: 2
};

const DEFAULT_EXECUTION_CONFIG = {
  timeout: 30000,
  continueOnError: true,
  collectMetrics: true
};

export class QueueService {
  constructor(config = {}) {
    this.retryConfig = { ...DEFAULT_RETRY_CONFIG, ...config.retry };
    this.executionConfig = { ...DEFAULT_EXECUTION_CONFIG, ...config.execution };
    this.metrics = {
      totalExecutions: 0,
      successfulExecutions: 0,
      failedExecutions: 0,
      totalDuration: 0,
      averageDuration: 0
    };
  }

  async executeSingleTask(task, apiEndpoint, signal) {
    const startTime = Date.now();
    let lastError = null;

    for (let attempt = 0; attempt <= this.retryConfig.maxRetries; attempt++) {
      try {
        if (signal?.aborted) {
          throw new DOMException('Aborted', 'AbortError');
        }

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), this.executionConfig.timeout);

        const response = await fetch(apiEndpoint || '/api/execute', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            taskId: task.id,
            prompt: task.prompt || task.description || task.content,
            context: this._buildContext(task),
            parameters: task.parameters || {},
            metadata: task.metadata || {}
          }),
          signal: signal || controller.signal
        });

        clearTimeout(timeoutId);

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({}));
          throw new Error(errorData.message || `HTTP ${response.status}: ${response.statusText}`);
        }

        const result = await response.json();
        const duration = Date.now() - startTime;

        this._recordMetrics(true, duration);

        return {
          success: true,
          taskId: task.id,
          result,
          duration,
          attempt: attempt + 1,
          timestamp: new Date().toISOString()
        };

      } catch (error) {
        if (error.name === 'AbortError') {
          throw error;
        }

        lastError = error;
        
        if (attempt < this.retryConfig.maxRetries) {
          const delay = this.retryConfig.retryDelay * 
            Math.pow(this.retryConfig.backoffMultiplier, attempt);
          await new Promise(resolve => setTimeout(resolve, delay));
        }
      }
    }

    const duration = Date.now() - startTime;
    this._recordMetrics(false, duration);

    return {
      success: false,
      taskId: task.id,
      error: lastError?.message || 'Unknown error',
      duration,
      attempt: this.retryConfig.maxRetries + 1,
      timestamp: new Date().toISOString()
    };
  }

  async executeQueue(tasks, apiEndpoint, signal, progressCallback) {
    const results = [];
    const startTime = Date.now();

    for (let i = 0; i < tasks.length; i++) {
      if (signal?.aborted) {
        results.push({
          taskId: tasks[i].id,
          success: false,
          error: 'Queue execution cancelled',
          skipped: true
        });
        continue;
      }

      const taskResult = await this.executeSingleTask(tasks[i], apiEndpoint, signal);
      results.push(taskResult);

      if (progressCallback) {
        progressCallback({
          currentIndex: i,
          totalTasks: tasks.length,
          currentTask: tasks[i],
          result: taskResult,
          progress: ((i + 1) / tasks.length) * 100
        });
      }

      // Check dependency chain - stop if continueOnError is false and task failed
      if (!taskResult.success && !this.executionConfig.continueOnError) {
        // Mark remaining tasks as skipped
        for (let j = i + 1; j < tasks.length; j++) {
          results.push({
            taskId: tasks[j].id,
            success: false,
            error: 'Previous task failed, execution stopped',
            skipped: true
          });
        }
        break;
      }
    }

    const totalDuration = Date.now() - startTime;

    return {
      results,
      metrics: {
        ...this.metrics,
        totalDuration,
        queueDuration: totalDuration,
        tasksProcessed: results.length,
        tasksSkipped: results.filter(r => r.skipped).length
      },
      summary: this._buildSummary(results, totalDuration),
      timestamp: new Date().toISOString()
    };
  }

  _buildContext(task) {
    return {
      ...(task.context || {}),
      dependencies: task.dependencies || [],
      priority: task.priority || 'normal',
      artifacts: task.artifacts || {}
    };
  }

  _recordMetrics(success, duration) {
    this.metrics.totalExecutions++;
    if (success) {
      this.metrics.successfulExecutions++;
    } else {
      this.metrics.failedExecutions++;
    }
    this.metrics.totalDuration += duration;
    this.metrics.averageDuration = this.metrics.totalDuration / this.metrics.totalExecutions;
  }

  _buildSummary(results, totalDuration) {
    const successful = results.filter(r => r.success && !r.skipped);
    const failed = results.filter(r => !r.success && !r.skipped);
    const skipped = results.filter(r => r.skipped);

    return {
      totalTasks: results.length,
      completedTasks: successful.length,
      failedTasks: failed.length,
      skippedTasks: skipped.length,
      successRate: results.length > 0 
        ? (successful.length / (results.length - skipped.length)) * 100 
        : 0,
      totalDuration,
      averageTaskDuration: successful.length > 0 
        ? successful.reduce((acc, r) => acc + r.duration, 0) / successful.length 
        : 0,
      errors: failed.map(r => ({
        taskId: r.taskId,
        error: r.error,
        attempt: r.attempt
      }))
    };
  }

  getMetrics() {
    return { ...this.metrics };
  }

  resetMetrics() {
    this.metrics = {
      totalExecutions: 0,
      successfulExecutions: 0,
      failedExecutions: 0,
      totalDuration: 0,
      averageDuration: 0
    };
  }
}

// Singleton instance
export const queueService = new QueueService();
```

<file_path>web/workbench/src/components/TaskQueueItem.jsx</file_path>
```jsx
import React, { useState } from 'react';

const STATUS_ICONS = {
  pending: '⏳',
  running: '🔄',
  completed: '✅',
  failed: '❌',
  skipped: '⏭️'
};

const STATUS_COLORS = {
  pending: '#6b7280',
  running: '#3b82f6',
  completed: '#10b981',
  failed: '#ef4444',
  skipped: '#9ca3af'
};

function TaskQueueItem({ 
  task, 
  index, 
  isCurrent, 
  onRemove, 
  onReorder,
  isDraggable = true 
}) {
  const [isExpanded, setIsExpanded] = useState(false);
  const [isDragOver, setIsDragOver] = useState(false);

  const handleDragStart = (e) => {
    if (!isDraggable) return;
    e.dataTransfer.setData('text/plain', index.toString());
    e.currentTarget.classList.add('dragging');
  };

  const handleDragOver = (e) => {
    if (!isDraggable) return;
    e.preventDefault();
    setIsDragOver(true);
  };

  const handleDragLeave = () => {
    setIsDragOver(false);
  };

  const handleDrop = (e) => {
    if (!isDraggable) return;
    e.preventDefault();
    setIsDragOver(false);
    const fromIndex = parseInt(e.dataTransfer.getData('text/plain'));
    if (fromIndex !== index) {
      onReorder(fromIndex, index);
    }
  };

  const handleDragEnd = () => {
    document.querySelectorAll('.task-queue-item').forEach(el => {
      el.classList.remove('dragging');
    });
  };

  const formatDuration = (ms) => {
    if (!ms) return '';
    if (ms < 1000) return `${ms}ms`;
    return `${(ms / 1000).toFixed(2)}s`;
  };

  const getStatusColor = (status) => STATUS_COLORS[status] || STATUS_COLORS.pending;

  return (
    <div
      className={`task-queue-item ${isCurrent ? 'current' : ''} ${isDragOver ? 'drag-over' : ''}`}
      style={{
        ...styles.container,
        borderLeft: `4px solid ${getStatusColor(task.status)}`,
        backgroundColor: isDragOver ? '#f0f9ff' : (isCurrent ? '#f8fafc' : '#ffffff')
      }}
      draggable={isDraggable}
      onDragStart={handleDragStart}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onDragEnd={handleDragEnd}
    >
      <div style={styles.header}>
        <div style={styles.index}>
          <span style={styles.indexNumber}>{index + 1}</span>
        </div>
        <div style={styles.icon}>
          {STATUS_ICONS[task.status] || STATUS_ICONS.pending}
        </div>
        <div style={styles.content}>
          <div style={styles.title}>
            {task.title || task.prompt?.substring(0, 50) || task.description?.substring(0, 50) || 'Untitled Task'}
          </div>
          <div style={styles.meta}>
            <span style={styles.statusBadge(task.status)}>
              {task.status}
            </span>
            {task.duration && (
              <span style={styles.duration}>
                {formatDuration(task.duration)}
              </span>
            )}
            {task.priority && (
              <span style={styles.priority(task.priority)}>
                {task.priority}
              </span>
            )}
          </div>
        </div>
        <div style={styles.actions}>
          <button
            onClick={() => setIsExpanded(!isExpanded)}
            style={styles.actionButton}
            title="Toggle details"
          >
            {isExpanded ? '▼' : '▶'}
          </button>
          {onRemove && (
            <button
              onClick={() => onRemove(task.id)}
              style={{...styles.actionButton, ...styles.removeButton}}
              title="Remove task"
            >
              ✕
            </button>
          )}
        </div>
      </div>
      
      {isExpanded && (
        <div style={styles.details}>
          <div style={styles.detailSection}>
            <strong>Task ID:</strong> {task.id}
          </div>
          {task.prompt && (
            <div style={styles.detailSection}>
              <strong>Prompt:</strong>
              <pre style={styles.pre}>{task.prompt}</pre>
            </div>
          )}
          {task.description && (
            <div style={styles.detailSection}>
              <strong>Description:</strong>
              <p>{task.description}</p>
            </div>
          )}
          {task.context && (
            <div style={styles.detailSection}>
              <strong>Context:</strong>
              <pre style={styles.pre}>{JSON.stringify(task.context, null, 2)}</pre>
            </div>
          )}
          {task.result && (
            <div style={styles.detailSection}>
              <strong>Result:</strong>
              <pre style={styles.pre}>
                {typeof task.result === 'string' 
                  ? task.result 
                  : JSON.stringify(task.result, null, 2)}
              </pre>
            </div>
          )}
          {task.error && (
            <div style={{...styles.detailSection, ...styles.errorSection}}>
              <strong>Error:</strong> {task.error}
            </div>
          )}
          {task.startedAt && (
            <div style={styles.detailSection}>
              <strong>Started:</strong> {new Date(task.startedAt).toLocaleString()}
            </div>
          )}
          {task.completedAt && (
            <div style={styles.detailSection}>
              <strong>Completed:</strong> {new Date(task.completedAt).toLocaleString()}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

const styles = {
  container: {
    border: '1px solid #e5e7eb',
    borderRadius: '8px',
    padding: '12px',
    marginBottom: '8px',
    cursor: 'grab',
    transition: 'all 0.2s ease',
    boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
  },
  header: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px'
  },
  index: {
    width: '28px',
    height: '28px',
    borderRadius: '50%',
    backgroundColor: '#f3f4f6',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    flexShrink: 0
  },
  indexNumber: {
    fontSize: '12px',
    fontWeight: '600',
    color: '#6b7280'
  },
  icon: {
    fontSize: '18px',
    flexShrink: 0
  },
  content: {
    flex: 1,
    minWidth: 0
  },
  title: {
    fontSize: '14px',
    fontWeight: '500',
    color: '#1f2937',
    whiteSpace: 'nowrap',
    overflow: 'hidden',
    textOverflow: 'ellipsis',
    marginBottom: '4px'
  },
  meta: {
    display: 'flex',
    gap: '8px',
    alignItems: 'center'
  },
  statusBadge: (status) => ({
    fontSize: '11px',
    padding: '2px 8px',
    borderRadius: '12px',
    backgroundColor: STATUS_COLORS[status] || '#e5e7eb',
    color: '#ffffff',
    fontWeight: '500',
    textTransform: 'uppercase'
  }),
  duration: {
    fontSize: '11px',
    color: '#6b7280'
  },
  priority: (priority) => ({
    fontSize: '11px',
    padding: '2px 8px',
    borderRadius: '12px',
    backgroundColor: priority === 'high' ? '#fef3c7' : 
                     priority === 'critical' ? '#fee2e2' : '#f3f4f6',
    color: priority === 'high' ? '#92400e' : 
           priority === 'critical' ? '#991b1b' : '#6b7280',
    fontWeight: '500'
  }),
  actions: {
    display: 'flex',
    gap: '4px',
    flexShrink: 0
  },
  actionButton: {
    background: 'none',
    border: 'none',
    cursor: 'pointer',
    padding: '4px 8px',
    borderRadius: '4px',
    fontSize: '12px',
    color: '#6b7280',
    transition: 'background-color 0.2s'
  },
  removeButton: {
    color: '#ef4444',
    opacity: 0.7
  },
  details: {
    marginTop: '12px',
    paddingTop: '12px',
    borderTop: '1px solid #e5e7eb',
    fontSize: '13px',
    color: '#4b5563'
  },
  detailSection: {
    marginBottom: '8px'
  },
  errorSection: {
    color: '#ef4444',
    backgroundColor: '#fef2f2',
    padding: '8px',
    borderRadius: '4px'
  },
  pre: {
    backgroundColor: '#f9fafb',
    padding: '8px',
    borderRadius: '4px',
    fontSize: '12px',
    overflowX: 'auto',
    whiteSpace: 'pre-wrap',
    wordBreak: 'break-word',
    margin: '4px 0'
  }
};

export default TaskQueueItem;
```

<file_path>web/workbench/src/components/TaskQueueEngine.jsx</file_position>after: 1</file_position>