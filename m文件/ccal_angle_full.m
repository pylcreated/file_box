function [angle_ris1_ris2, angle_ris1_ris3, angle_ris1_ris4, angle_ris1_rx, angle_ris2_ris3, angle_ris2_ris4, angle_ris2_rx, angle_ris3_ris4, angle_ris3_rx, angle_ris4_rx] = ccal_angle_full(p1,p2,p3,p4)
%CCAL_ANGLE_V2 此处显示有关此函数的摘要
%   此处显示详细说明
    global Tx;
    global Rx;
    global cor_z;
    
    global center_ris1_x;
    global center_ris1_y;
    global center_ris1_z;
    
    global center_ris2_x;
    global center_ris2_y;
    global center_ris2_z;
    
    global center_ris3_x;
    global center_ris3_y;
    global center_ris3_z;

    global center_ris4_x;
    global center_ris4_y;
    global center_ris4_z;

    global  cor_ris1_x;                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                
    global  cor_ris1_y;
    
    global  cor_ris2_x;
    global  cor_ris2_y;
    
    global  cor_ris3_x;
    global  cor_ris3_y;
    
    global  cor_ris4_x;
    global  cor_ris4_y;

    location_ris1=[center_ris1_x;center_ris1_y];
    location_ris2=[center_ris2_x;center_ris2_y];
    location_ris3=[center_ris3_x;center_ris3_y];
    location_ris4=[center_ris4_x;center_ris4_y];

    location_tx=Tx(1:2)';
    location_rx=Rx(1:2)';

    p1=deg2rad(540-p1);
    p2=deg2rad(540-p2);
    p3=deg2rad(540-p3);
    p4=deg2rad(540-p4);
    %% RIS1
    angle_ris1_rx = make_angle(location_ris1,location_rx,p1)
    angle_ris1_ris2 = make_angle(location_ris1,location_ris2,p1)
    angle_ris1_ris3 = make_angle(location_ris1,location_ris3,p1)
    angle_ris1_ris4 = make_angle(location_ris1,location_ris4,p1)

    %% RIS2
    angle_ris2_rx = make_angle(location_ris2, location_rx,p2)
    angle_ris2_ris3 = make_angle(location_ris2, location_ris3,p2)
    angle_ris2_ris4 = make_angle(location_ris2, location_ris4,p2)

    %% RIS3
    angle_ris3_rx = make_angle(location_ris3, location_rx,p3)
    angle_ris3_ris4 = make_angle(location_ris3, location_ris4,p3)

    %% RIS4
    angle_ris4_rx=make_angle(location_ris4, location_rx, p4)
end

function angle_risa_risb=make_angle(location_risa,location_risb,p_risa)
    % RIS a为出发点 RIS b为结束点
     rotate_risa=[cos(p_risa),-sin(p_risa);sin(p_risa),cos(p_risa)];
     shift_risa=location_risa;

     location_risa_temp=location_risa-shift_risa;
     location_risa_temp=rotate_risa*location_risa_temp;

     location_risb_temp=location_risb-shift_risa;
     location_risb_temp=rotate_risa*location_risb_temp;


     angle_risa_risb=location_risb_temp;  
     [angle_risa_risb,~]=cart2pol(angle_risa_risb(1),angle_risa_risb(2));
     
     % 防止数据浮动导致计算不出0
     if angle_risa_risb<pi/2+10^(-13)&&angle_risa_risb>pi/2-10^(-13)
         angle_risa_risb=0;
     elseif pi/2<angle_risa_risb&&angle_risa_risb<pi
           angle_risa_risb=rad2deg(angle_risa_risb)-90;
     elseif angle_risa_risb<pi/2&&0<angle_risa_risb
           angle_risa_risb=-(90-rad2deg(angle_risa_risb));
     else
         angle_risa_risb=nan;
     end
end

%% 废弃代码
%      rotate_ris1=[cos(p1),-sin(p1);sin(p1),cos(p1)]
%      shift_ris1=location_ris1-O;
% 
%      location_ris1_temp=location_ris1-shift_ris1;
%      location_ris1_temp=rotate_ris1*location_ris1_temp;
% 
%      location_ris2_temp=location_ris2-shift_ris1;
%      location_ris2_temp=rotate_ris1*location_ris2_temp;
% 
%      location_ris3_temp=location_ris3-shift_ris1;
%      location_ris3_temp=rotate_ris1*location_ris3_temp;
% 
%      location_ris4_temp=location_ris4-shift_ris1;
%      location_ris4_temp=rotate_ris1*location_ris4_temp;
% 
%      location_tx_temp=location_tx-shift_ris1;
%      location_tx_temp=rotate_ris1*location_tx_temp;
% 
%      location_rx_temp=location_rx-shift_ris1;
%      location_rx_temp=rotate_ris1*location_rx_temp;     
% 
% %     figure;
% %      plot(location_ris1_temp(1),location_ris1_temp(2),'r*')
% %      hold on;
% %      plot(location_ris2_temp(1),location_ris2_temp(2),'b*')
% %      hold on;
% %      plot(location_ris3_temp(1),location_ris3_temp(2),'g*')
% %      hold on;
% %      plot(location_ris4_temp(1),location_ris4_temp(2),'m*')
% %      hold on;
% %      plot(location_tx_temp(1),location_tx_temp(2),'c*')
% %      hold on;
% %      plot(location_rx_temp(1),location_rx_temp(2),'k*')
% %      hold on;
% %     axis equal
% %     xlim([-5,15]);
% %     ylim([-5,15]);
% %     zlim([0,15]);
% 
%      angle_ris1_ris2=location_ris2_temp;  
%      [angle_ris1_ris2,~]=cart2pol(angle_ris1_ris2(1),angle_ris1_ris2(2));
%      if 0<angle_ris1_ris2<pi/2
%            angle_ris1_ris2=90-rad2deg(angle_ris1_ris2);
%      elseif pi/2<angle_ris1_ris2<pi
%            angle_ris1_ris2=rad2deg(angle_ris1_ris2)-90;
%      elseif angle_ris1_ris2==pi/2
%          angle_ris1_ris2=0;
%      end
% 
%       angle_ris1_ris2=location_ris2_temp;  
%      [angle_ris1_ris2,~]=cart2pol(angle_ris1_ris2(1),angle_ris1_ris2(2));
%      if 0<angle_ris1_ris2<pi/2
%            angle_ris1_ris2=90-rad2deg(angle_ris1_ris2);
%      elseif pi/2<angle_ris1_ris2<pi
%            angle_ris1_ris2=rad2deg(angle_ris1_ris2)-90;
%      elseif angle_ris1_ris2==pi/2
%          angle_ris1_ris2=0;
%      end