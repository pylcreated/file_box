clc;
clear;
close all;

% addpath('funtion_store')
rmpath('funtion_store')
%% 参数的预定义
% 中垂线以左的角度为正，以右为负

global d;
global BB;
global f;
global lambda;
global Tx;
global Rx;
global cor_z;

global  cor_ris1_x;
global  cor_ris1_y;
global  cor_ris1_z;

% Definition of x, y, z coordinates for metasurface 2.
global  cor_ris2_x;
global  cor_ris2_y;
global  cor_ris2_z;

% Definition of x, y, z coordinates for metasurface 3.
global  cor_ris3_x;
global  cor_ris3_y;
global  cor_ris3_z;

% Definition of x, y, z coordinates for metasurface 4.
global  cor_ris4_x;
global  cor_ris4_y;
global  cor_ris4_z;

% Definition of the central coordinates for metasurface 1.
global center_ris1_x;
global center_ris1_y;
global center_ris1_z;

% Definition of the central coordinates for metasurface 2.
global center_ris2_x;
global center_ris2_y;
global center_ris2_z;

% Definition of the central coordinates for metasurface 3.
global center_ris3_x;
global center_ris3_y;
global center_ris3_z;

% Definition of the central coordinates for metasurface 4.
global center_ris4_x;
global center_ris4_y;
global center_ris4_z;

global dis_center_rx;
global dis_center_tx;
global R;

global dis_g1
global dis_g2
global dis_u1
global dis_u2
global dis_u3
global dis_h1
global dis_h2
global dis_h3
global g1 g2 g3 g4 u1 u2 u3 u4 h12 h23 h34 h13 h14 h24 Los
global Nx
global Ny
global flag_need_dir_graph;
global flag_deg
global flag

global MTS_ele_num

f = 2.4*1e9; % 闃靛厓鍙戝皠淇″彿棰戠巼
c = 3*1e8; % 澹伴??
lambda = c/f; % 娉㈤暱

d = 0.0195;

MTS_ele_num=16;
Nx = 16; %x杞撮樀鍏冩暟
Ny = 16; %y杞撮樀鍏冩暟
NA = 181; %閲囨牱鐜?
NE = 181;


% 閲忓寲璧峰瑙掑害
flag_deg = 0;

% coding0123涓娇鐢ㄧ殑鏌愪釜鏍囧織
flag = 1;

%% 对路径衰减系数BB的设置

BB = 0.178^2;
% BB = 0.001;
% BB = 0.0001;
% BB = 0.0005;

% for ii=1:1:17
    %% 放置超表面
    shift=5;

%     temp=ii*10;
    temp=60;
    p1 = 180;
    p2 = 180+90;
    p3 = 90;
    p4 = 0;

    x1 = shift-7.5*d*cos(deg2rad(p1));
    y1 = shift-7.5*d*sin(deg2rad(p1));
    z1 = 1;

    x2 = shift + 3*cosd(50)-7.5*d*cos(deg2rad(p2));
    y2 = shift + 3*sind(50)-7.5*d*cos(deg2rad(p2));
x2 = 3.9;
y2 = 6.7;
p2 = 90;

    z2 = 1;

    x3 = 0;
    y3 = 0;
    z3 = 1;

    x4 = 0;
    y4 = 0;
    z4 = 1;

    set_4_ris(x1, y1, z1, p1, x2, y2, z2, p2, x3, y3, z3, p3, x4, y4, z4, p4);

    % Rx = [center_ris2_x - 2  center_ris2_y, start_z+(2 - 1.09)+7.5*d];
    % Rx = [center_ris2_x - 2  center_ris2_y, start_z+(2.41 - 1.09)+7.5*d];
    % Rx = [center_ris2_x - 2  center_ris2_y, start_z+(0.76 - 1.09)+7.5*d];
    % Rx = [center_ris2_x - 2  center_ris2_y, start_z+(0.43 - 1.09)+7.5*d];
    Rx = [center_ris2_x + 1*cosd(temp+90), center_ris2_y + 1*sind(temp+90), 1];
    Rx = [6.0623,7.8079,1];
    Tx = [center_ris1_x + 0.5*cosd(90), center_ris1_y + 0.5*sind(90), 1];
    ddraw();
    %对于两个超表面，第一个用红色，第二个用绿色，Tx用蓝色，Rx用红色
    %% 计算角度
    [Angle_ris1_ris2, Angle_ris1_ris3, Angle_ris1_ris4, Angle_ris1_rx, Angle_ris2_ris3, Angle_ris2_ris4, Angle_ris2_rx, Angle_ris3_ris4, Angle_ris3_rx, Angle_ris4_rx] = ccal_angle_full(p1,p2,p3,p4);
    clc
    disp(['RIS1-RIS2:' string(Angle_ris1_ris2)])
    disp(['RIS2-Rx' string(Angle_ris2_rx)]) 
    disp(['RIS1-Rx' string(Angle_ris1_rx)]) 
    %% 实际去计算信道
    %     [g1, g2, h1, h2, h3, u1, u2, u3] = ccal_channel(100);

    K_dB_channel = 10;
    K_dB_Los = 10;

    N_g1 = 2;
    N_g2 = 2;
    N_g3 = 2;
    N_g4 = 2;
    N_u1 = 2;
    N_u2 = 2;
    N_u3 = 2;
    N_u4 = 2;
    N_h12 = 2;
    N_h13 = 2;
    N_h14 = 2;
    N_h23 = 2;
    N_h24= 2;
    N_h34 = 2;
    N_Los = 2;

    % 瑙嗚窛璺緞鐨凨鍊艰皟鏁?
    N_Los = 10;

    [g1, g2, g3, g4,...
        u1, u2, u3, u4, ...
        h12, h13, h14, h23, h24, h34, ...
        Los] = ccal_channel_4_Ris(K_dB_channel, K_dB_Los, ...
        N_g1, N_g2, N_g3, N_g4, ...
        N_u1, N_u2, N_u3, N_u4, ...
        N_h12, N_h13, N_h14, N_h23, N_h24, N_h34,...
        N_Los, 2);

    Los = 0;
%     h12 = zeros(256,256);
    %% 功能选择

    % 鏌ョ湅 浼樺寲鏂规硶 缁撴灉
    old = 0;

    % RF-Magus算法
    flag_discrete_AO = 1;

    % 转期刊的算法
    flag_align = 0;

    % 閫夋嫨瓒呰〃闈㈡暟閲?

    if ~isnan(Angle_ris1_rx)
        flag_ris_num = 1;
    end

    if ~isnan(Angle_ris1_ris2)&&~isnan(Angle_ris2_rx)
        flag_ris_num = 2;
    end

    if ~isnan(Angle_ris1_ris2)&&~isnan(Angle_ris2_ris3)&&~isnan(Angle_ris3_rx)
        flag_ris_num = 3;
    end

    if ~isnan(Angle_ris1_ris2)&&~isnan(Angle_ris2_ris3)&&~isnan(Angle_ris3_ris4)&&~isnan(Angle_ris4_rx)
        flag_ris_num = 4;
    end



     %% old 方法
    if old == 1
        % 只使用 Ris1 的单跳链路的标准Beamforming模值（方向对齐）
        if ~isnan(Angle_ris1_rx)
            [ans_ris1_dir, ans_ris1_dir_qua, temp_phi1] = one_ris_beamforming_dir(Ang_ris1_rx);
        end

        % 只使用 Ris1 和 Ris2 的单跳链路的标准Beamforming模值
        if ~isnan(Angle_ris1_ris2)&&~isnan(Angle_ris2_rx)
            [ans_ris2, ans_ris2_qua, ~, ~]  = two_ris_beamforming(Ang_ris1_ris2, Ang_ris2_rx);
        end

        % 只使用 Ris1 和 Ris2 和 Ris3 的单跳链路的标准Beamforming模值比较
        if ~isnan(Angle_ris1_ris2)&&~isnan(Angle_ris2_ris3)&&~isnan(Angle_ris3_rx)
            [ans_ris3, ans_ris3_qua, ~, ~, ~] = three_ris_beamforming(Ang_ris1_ris2, Ang_ris2_ris3, Ang_ris3_rx);
        end

        % 只使用 Ris1 和 Ris2 和 Ris3 和 Ris4
        if ~isnan(Angle_ris1_ris2)&&~isnan(Angle_ris2_ris3)&&~isnan(Angle_ris3_ris4)&&~isnan(Angle_ris4_rx)
            [ans_ris4, ans_ris4_qua, ~, ~, ~, ~] = four_ris_beamforming(Ang_ris1_ris2, Ang_ris2_ris3, Ang_ris3_ris4, Ang_ris4_rx);

        end
        phi1_d=diag(temp_phi1)
        phi2_d=eye(256)
        phi3_d=eye(256)
        phi4_d=eye(256)

    end
%% 使用JCH修改的AO代码
    times=2;
    flag_need_dir_graph=1;

    if flag_discrete_AO == 1
        tic
        [phi1_d, phi2_d, phi3_d, phi4_d, ~, ~, ~, ~, dB_H] = AO_4_ris_discrete_JCH(times, flag_ris_num, flag_need_dir_graph);
        toc
    end
    ["discrete AO is done"]
