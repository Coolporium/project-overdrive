import React, { useState, useEffect } from 'react';
import { 
  TrendingUp, 
  Users, 
  Eye, 
  Heart, 
  Calendar,
  Zap,
  Brain,
  Target,
  Star,
  ArrowUpRight,
  Play
} from 'lucide-react';
import Card from '../components/UI/Card';
import LoadingSpinner from '../components/UI/LoadingSpinner';
import { dashboardAPI, contentAPI } from '../services/api';
import { useApp } from '../contexts/AppContext';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [chartData, setChartData] = useState(null);
  const [aiInsights, setAiInsights] = useState(null);
  const [quickStats, setQuickStats] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const { showNotification } = useApp();

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setIsLoading(true);
      const [statsRes, chartRes, insightsRes, quickRes] = await Promise.all([
        dashboardAPI.getStats(),
        dashboardAPI.getAnalyticsChart(30),
        dashboardAPI.getAIInsights(),
        dashboardAPI.getQuickStats()
      ]);

      setStats(statsRes.data);
      setChartData(chartRes.data);
      setAiInsights(insightsRes.data);
      setQuickStats(quickRes.data);
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
      showNotification('Error', 'Failed to load dashboard data', 'error');
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <LoadingSpinner size="large" />
      </div>
    );
  }

  const StatCard = ({ title, value, change, icon: Icon, color = 'purple', trend = 'up' }) => (
    <Card hover className="relative overflow-hidden">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-slate-600 dark:text-slate-400">{title}</p>
          <p className="text-2xl font-bold text-slate-900 dark:text-slate-100 mt-1">
            {typeof value === 'number' ? value.toLocaleString() : value}
          </p>
          {change && (
            <div className={`flex items-center mt-2 text-sm ${
              trend === 'up' ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400'
            }`}>
              <TrendingUp className={`w-4 h-4 mr-1 ${trend === 'down' ? 'rotate-180' : ''}`} />
              {change}%
            </div>
          )}
        </div>
        <div className={`p-3 rounded-lg bg-gradient-to-r ${
          color === 'purple' ? 'from-purple-500 to-pink-500' :
          color === 'blue' ? 'from-blue-500 to-cyan-500' :
          color === 'green' ? 'from-green-500 to-emerald-500' :
          'from-yellow-500 to-orange-500'
        }`}>
          <Icon className="w-6 h-6 text-white" />
        </div>
      </div>
    </Card>
  );

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-slate-900 dark:text-slate-100">
            Welcome back! 🚀
          </h1>
          <p className="text-slate-600 dark:text-slate-400 mt-1">
            Here's what's happening with your content empire
          </p>
        </div>
        <div className="flex items-center space-x-3">
          <Card padding="p-3" className="flex items-center space-x-2">
            <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
            <span className="text-sm text-slate-600 dark:text-slate-400">All systems operational</span>
          </Card>
        </div>
      </div>

      {/* Key Stats */}
      {stats && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatCard
            title="Total Views"
            value={stats.total_views}
            change={stats.growth_rate}
            icon={Eye}
            color="blue"
            trend={stats.growth_rate > 0 ? 'up' : 'down'}
          />
          <StatCard
            title="Subscribers"
            value={stats.total_subscribers}
            change={15.2}
            icon={Users}
            color="green"
          />
          <StatCard
            title="Engagement Rate"
            value={`${stats.engagement_rate}%`}
            change={2.4}
            icon={Heart}
            color="purple"
          />
          <StatCard
            title="Content Published"
            value={stats.published_content}
            change={8.7}
            icon={Play}
            color="yellow"
          />
        </div>
      )}

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Performance Chart */}
        <div className="lg:col-span-2">
          <Card>
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">
                Performance Overview
              </h3>
              <div className="flex items-center space-x-2 text-sm text-slate-600 dark:text-slate-400">
                <div className="w-3 h-3 bg-purple-500 rounded-full"></div>
                <span>Views</span>
                <div className="w-3 h-3 bg-pink-500 rounded-full ml-4"></div>
                <span>Engagement</span>
              </div>
            </div>
            
            {/* Simplified chart visualization */}
            <div className="h-64 bg-gradient-to-r from-purple-50 to-pink-50 dark:from-purple-900/20 dark:to-pink-900/20 rounded-lg flex items-end justify-center p-4">
              <div className="flex items-end space-x-2 h-full w-full max-w-md">
                {Array.from({ length: 12 }, (_, i) => {
                  const height = Math.random() * 80 + 20;
                  return (
                    <div
                      key={i}
                      className="bg-gradient-to-t from-purple-500 to-pink-500 rounded-t flex-1 min-h-[20px] hover:opacity-80 transition-opacity cursor-pointer"
                      style={{ height: `${height}%` }}
                    />
                  );
                })}
              </div>
            </div>
          </Card>
        </div>

        {/* AI Insights Panel */}
        <div className="space-y-6">
          <Card gradient>
            <div className="flex items-center space-x-3 mb-4">
              <div className="p-2 bg-gradient-to-r from-purple-500 to-pink-500 rounded-lg">
                <Brain className="w-5 h-5 text-white" />
              </div>
              <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100">
                AI Insights
              </h3>
            </div>
            
            {aiInsights && (
              <div className="space-y-3">
                {aiInsights.trending_insights?.slice(0, 3).map((insight, index) => (
                  <div key={index} className="p-3 bg-white/50 dark:bg-slate-700/50 rounded-lg">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-slate-900 dark:text-slate-100">
                        {insight.title}
                      </span>
                      <span className="text-xs text-purple-600 dark:text-purple-400">
                        {Math.round(insight.confidence * 100)}%
                      </span>
                    </div>
                    <p className="text-xs text-slate-600 dark:text-slate-400">
                      {insight.description}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </Card>

          {/* Quick Actions */}
          <Card>
            <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100 mb-4">
              Quick Actions
            </h3>
            <div className="space-y-3">
              <button className="w-full flex items-center justify-between p-3 bg-gradient-to-r from-purple-50 to-pink-50 dark:from-purple-900/20 dark:to-pink-900/20 rounded-lg hover:from-purple-100 hover:to-pink-100 dark:hover:from-purple-900/30 dark:hover:to-pink-900/30 transition-all">
                <div className="flex items-center space-x-3">
                  <Zap className="w-5 h-5 text-purple-600 dark:text-purple-400" />
                  <span className="text-sm font-medium text-slate-900 dark:text-slate-100">
                    Generate Content Ideas
                  </span>
                </div>
                <ArrowUpRight className="w-4 h-4 text-slate-400" />
              </button>
              
              <button className="w-full flex items-center justify-between p-3 bg-gradient-to-r from-blue-50 to-cyan-50 dark:from-blue-900/20 dark:to-cyan-900/20 rounded-lg hover:from-blue-100 hover:to-cyan-100 dark:hover:from-blue-900/30 dark:hover:to-cyan-900/30 transition-all">
                <div className="flex items-center space-x-3">
                  <Calendar className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                  <span className="text-sm font-medium text-slate-900 dark:text-slate-100">
                    Schedule Content
                  </span>
                </div>
                <ArrowUpRight className="w-4 h-4 text-slate-400" />
              </button>
              
              <button className="w-full flex items-center justify-between p-3 bg-gradient-to-r from-green-50 to-emerald-50 dark:from-green-900/20 dark:to-emerald-900/20 rounded-lg hover:from-green-100 hover:to-emerald-100 dark:hover:from-green-900/30 dark:hover:to-emerald-900/30 transition-all">
                <div className="flex items-center space-x-3">
                  <Target className="w-5 h-5 text-green-600 dark:text-green-400" />
                  <span className="text-sm font-medium text-slate-900 dark:text-slate-100">
                    Analyze Performance
                  </span>
                </div>
                <ArrowUpRight className="w-4 h-4 text-slate-400" />
              </button>
            </div>
          </Card>
        </div>
      </div>

      {/* Top Performing Content */}
      {stats?.top_performing_content && (
        <Card>
          <h3 className="text-lg font-semibold text-slate-900 dark:text-slate-100 mb-4">
            🏆 Top Performing Content
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            {stats.top_performing_content.slice(0, 3).map((content, index) => (
              <div key={content.id} className="p-4 bg-gradient-to-r from-slate-50 to-slate-100 dark:from-slate-700 dark:to-slate-800 rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <div className={`w-6 h-6 rounded-full flex items-center justify-center text-white text-sm font-bold ${
                      index === 0 ? 'bg-yellow-500' : index === 1 ? 'bg-gray-400' : 'bg-orange-600'
                    }`}>
                      {index + 1}
                    </div>
                    <span className="text-sm text-purple-600 dark:text-purple-400 font-medium">
                      {content.platform}
                    </span>
                  </div>
                  <Star className="w-4 h-4 text-yellow-500" />
                </div>
                <h4 className="font-medium text-slate-900 dark:text-slate-100 mb-2 line-clamp-2">
                  {content.title}
                </h4>
                <div className="flex items-center justify-between text-sm text-slate-600 dark:text-slate-400">
                  <span>{content.analytics?.views?.toLocaleString() || '0'} views</span>
                  <span>{content.analytics?.likes?.toLocaleString() || '0'} likes</span>
                </div>
              </div>
            ))}
          </div>
        </Card>
      )}
    </div>
  );
};

export default Dashboard;